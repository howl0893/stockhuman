// Playback only. No localization, physics or temporal interpolation in the renderer.
const $ = (id) => document.getElementById("s" + id);
const fmt = (n, d = 2) => (Number.isFinite(n) ? n.toFixed(d) : "—");
const xy = (v) => (v ? v.map((x) => fmt(x)).join(", ") : "—");
const rows = (items) =>
  "<dl>" +
  items.map(([a, b]) => "<dt>" + a + "</dt><dd>" + b + "</dd>").join("") +
  "</dl>";
const layers = [
  "Mover · calculated",
  "Neighbors · calculated",
  "Actuators · calculated",
  "Combined · calculated",
  "Raw ADC",
  "Estimated actuator",
  "Compensated",
  "Residual error",
  "Motion EMF · calculated",
  "Switching · proxy",
  "Corrected pickup",
];
const colors = ["#008356", "#1c60e2", "#e06a00", "#8454ba"];
function menu(id, items) {
  $(id).replaceChildren(...items.map(([text, v]) => new Option(text, v)));
}
function shade(value) {
  const t = Math.min(1, Math.sqrt(Math.abs(value)));
  const end = value < 0 ? [40, 85, 184] : [208, 65, 37];
  return (
    "rgb(" +
    [210, 219, 220].map((x, i) => Math.round(x + t * (end[i] - x))).join(",") +
    ")"
  );
}
function canvas(node) {
  const w = node.clientWidth,
    h = node.clientHeight;
  if (node.width !== 2 * w || node.height !== 2 * h) {
    node.width = 2 * w;
    node.height = 2 * h;
  }
  const ctx = node.getContext("2d");
  ctx.setTransform(2, 0, 0, 2, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return [ctx, w, h];
}
function map(r, f, p, ref, k, selected) {
  const [c, w, h] = canvas($("Map"));
  const coil = k >= 8,
    sites = coil ? r.sites : r.points;
  const values = coil ? p.coils[k - 8] : p.fields[k];
  const flags = coil ? p.free : p.mask;
  const { actual } = f;
  const a = r.frames[0].actual,
    b = r.frames.at(-1).actual;
  const cx = (a[0] + b[0]) / 2,
    cy = (a[1] + b[1]) / 2;
  const u = Math.min(
    ...sites.flatMap(([x, y]) => [
      (w - 34) / (2 * Math.abs(x - cx)),
      (h - 34) / (2 * Math.abs(y - cy)),
    ]),
    w / (130 + Math.abs(b[0] - a[0])),
    h / (130 + Math.abs(b[1] - a[1])),
  );
  const project = ([x, y]) => [w / 2 + (x - cx) * u, h / 2 - (y - cy) * u];
  function line(a, b, color, width = 1) {
    c.beginPath();
    c.moveTo(...a);
    c.lineTo(...b);
    c.strokeStyle = color;
    c.lineWidth = width;
    c.stroke();
  }
  function dot(q, radius, fill, edge, width = 1) {
    c.beginPath();
    c.arc(...q, radius, 0, Math.PI * 2);
    if (fill) {
      c.fillStyle = fill;
      c.fill();
    }
    if (edge) {
      c.strokeStyle = edge;
      c.lineWidth = width;
      c.stroke();
    }
  }
  for (let x = -75; x <= 425; x += 50) {
    line(project([x, -75]), project([x, 425]), "#dbe2e1");
    line(project([-75, x]), project([425, x]), "#dbe2e1");
  }
  for (const v of r.parked) dot(project(v), 14 * u, "#eff2ef", "#bdc9c5");
  c.setLineDash([4, 3]);
  for (let i = 1; i < r.frames.length; i++)
    line(
      project(r.frames[i - 1].actual),
      project(r.frames[i].actual),
      "#97b3a7",
      2,
    );
  c.setLineDash([]);
  const coords = sites.map(project);
  const size = Math.min(10, (coil ? 16.67 : r.settings.pitch) * u * 0.27);
  coords.forEach((q, i) => {
    const [x, y] = q,
      m = flags[i],
      active = m === 1 && p.status === "accepted" && (!coil || p.used);
    const unavailable = !m && (k === 4 || k === 6 || k === 7 || k === 10);
    dot(
      q,
      size,
      unavailable ? "#f0f1ef" : shade(values[i] / +$("Range").value),
      active ? "#38635b" : "#b8c6c3",
      active ? 1.3 : 1,
    );
    if (m === 2) dot(q, size + 2, null, "#c53422", 2);
    if (m === 0 || m === 3)
      line(
        [x - size, y + size],
        [x + size, y - size],
        m ? "#ac834c" : "#768081",
        2,
      );
    if (i === selected) dot(q, size + 5, null, "#192e32", 2);
  });
  const origin = project(actual);
  const gain = +$("Gain").value;
  function marker(point, index) {
    if (!point) return;
    const q = project(point).map((v, i) => origin[i] + gain * (v - origin[i]));
    const col = colors[index];
    if (index) line(origin, q, col, 2);
    dot(q, [11, 7, 4, 14][index], index === 2 ? col : null, col, 2);
  }
  if ($("True").checked) marker(actual, 0);
  if ($("Est").checked) marker(f.estimate, 1);
  if ($("Pred").checked) marker(f.prediction, 2);
  if (ref) marker(ref.estimate, 3);
  c.fillStyle = "#375054";
  c.fillText("25 mm", 10, h - 12);
  line([10, h - 6], [10 + 25 * u, h - 6], "#375054", 2);
  $("Map").onclick = (e) => {
    const d = coords.map(([x, y]) => Math.hypot(x - e.offsetX, y - e.offsetY));
    $("Point").selectedIndex = d.indexOf(Math.min(...d));
    $("Point").onchange();
  };
}
function chart(r, peer, index) {
  const [c, w, h] = canvas($("Chart"));
  const top = Math.max(
    0.1,
    ...[r, peer].flatMap((d) => (d ? d.frames.map((f) => f.present ?? 0) : [])),
  );
  $("Caption").textContent =
    "Estimate vs present · 0–" +
    fmt(top) +
    " mm   /   Blue · selected" +
    (peer ? "    Purple · comparison" : "");
  for (const [d, col] of [
    [r, colors[1]],
    [peer, colors[3]],
  ]) {
    if (!d) continue;
    c.beginPath();
    d.frames.forEach((f, i) => {
      if (f.present != null)
        c.lineTo(
          (i * w) / (d.frames.length - 1),
          h - 2 - ((h - 4) * f.present) / top,
        );
    });
    c.strokeStyle = col;
    c.lineWidth = 1.6;
    c.stroke();
  }
  c.fillStyle = "#213431";
  c.fillRect((index * (w - 1)) / (r.frames.length - 1), 0, 1, h);
}
export function setup(read, pause) {
  const dlg = document.getElementById("senseLab");
  let catalog,
    group,
    r,
    peer,
    items,
    index = 0,
    anim = 0,
    ticket = 0;
  function stop() {
    cancelAnimationFrame(anim);
    anim = 0;
    $("Play").textContent = "▶";
  }
  function draw() {
    if (!r || !dlg.open) return;
    const f = r.frames[index],
      p = r.packets[f.packet],
      s = r.summary;
    const k = +$("Layer").value,
      i = $("Point").selectedIndex,
      coil = k >= 8;
    const trip = s.trip != null && f.t >= s.trip;
    $("Now").textContent = fmt(f.t, 3) + " s";
    $("Time").value = index;
    map(r, f, p, peer?.frames[index], k, i);
    chart(r, peer, index);
    $("Status").classList.toggle("warn", trip || p.status !== "accepted");
    $("Status").textContent =
      fmt(p.t * 1000, 0) +
      " ms · " +
      p.status +
      " · " +
      (trip
        ? (group === "closed" ? "Drive inhibited" : "Tracking lost") +
          (s.recovered != null && f.t >= s.recovered ? " · data resumed" : "")
        : f.enabled
          ? "Tracking"
          : "Awaiting delivery");
    if (r.settings.method === "Coils")
      $("Status").textContent += " · Relative only, assumed start";
    $("Stats").innerHTML = rows([
      [
        "Delivered stamp / age",
        fmt(f.stamp == null ? null : f.stamp * 1000, 0) +
          " / " +
          fmt(f.age, 0) +
          " ms",
      ],
      [
        "Fit / travel since sample",
        fmt(f.measurement) + " / " + fmt(f.lag) + " mm",
      ],
      [
        "Estimate / prediction now",
        fmt(f.present) + " / " + fmt(f.error) + " mm",
      ],
      ["Run fit RMS / max", fmt(s.rms) + " / " + fmt(s.peak) + " mm"],
      ["Velocity RMS · enabled", fmt(s.velocityRms) + " mm/s"],
      [
        "Accepted / rejected / lost",
        [s.accepted, s.rejected, s.missed].join(" / "),
      ],
    ]);
    $("Peer").textContent = peer
      ? peer.name +
        " · " +
        fmt(peer.frames[index].present) +
        " mm now · " +
        fmt(peer.summary.rms) +
        " mm fit RMS · " +
        fmt(peer.summary.velocityRms) +
        " mm/s velocity RMS"
      : "";
    const m = (coil ? p.free : p.mask)[i];
    const label =
      m === 1
        ? p.status === "accepted" && (!coil || p.used)
          ? "Used"
          : "Unused"
        : ["Unavailable", null, "Saturated", "Parked mask"][m];
    const reading = (v, j) =>
      !m && [4, 6, 7, 10].includes(j) ? "—" : fmt(v, coil ? 1 : 3);
    $("Probe").innerHTML = rows([
      [
        label,
        coil
          ? "Layer " +
            (1 + r.layers[i]) +
            " · " +
            fmt(0.45 * r.layers[i]) +
            " mm"
          : "3 mm below top coil",
      ],
      [
        "Selected signal",
        reading(coil ? p.coils[k - 8][i] : p.fields[k][i], k) +
          (coil ? " µV" : " mT"),
      ],
      ...(r.bankAgeMs
        ? [
            [
              "Probe / scan end",
              fmt(1000 * p.t - r.bankAgeMs[i], 0) +
                " / " +
                fmt(1000 * p.t, 0) +
                " ms",
            ],
          ]
        : []),
      ...(coil
        ? [
            [
              "Motion / switch µV",
              reading(p.coils[0][i], 8) + " / " + reading(p.coils[1][i], 9),
            ],
            ["Corrected µV", reading(p.coils[2][i], 10)],
          ]
        : [
            [
              "Raw / corrected mT",
              [4, 6].map((j) => reading(p.fields[j][i], j)).join(" / "),
            ],
            ["Residual mT", reading(p.fields[7][i], 7)],
            ["Clips · run", s.clipped],
          ]),
    ]);
    $("Motion").innerHTML = rows([
      ["Actual mm", xy(f.actual)],
      ["Lift mm", fmt(f.z)],
      ["Estimate mm", xy(f.estimate)],
      ["Prediction mm", xy(f.prediction)],
      ["Estimated mm/s", xy(f.velocity)],
      ["Velocity error mm/s", fmt(f.velocityError)],
      ["Prediction RMS mm", fmt(s.predictionRms)],
    ]);
  }
  function seek(i) {
    index = Math.max(0, Math.min(r.frames.length - 1, i));
    draw();
  }
  function jump(i) {
    stop();
    seek(i);
  }
  function probes() {
    const coil = +$("Layer").value >= 8;
    menu(
      "Range",
      (coil ? [3000, 300, 30] : [80, 8, 1, 0.2]).map((v) => [
        "±" + v + (coil ? " µV" : " mT"),
        v,
      ]),
    );
    const sites = coil ? r.sites : r.points;
    menu(
      "Point",
      sites.map((p, i) => [
        (coil ? "Coil " : "Probe ") + (i + 1) + " · " + xy(p) + " mm",
        i,
      ]),
    );
    const a = r.frames[index].actual;
    const d = sites.map(([x, y]) => Math.hypot(x - a[0], y - a[1]));
    $("Point").selectedIndex = d.indexOf(Math.min(...d));
    $("Legend").innerHTML =
      "<span>− <i></i> + √ scale</span><span>Dark rim · used &nbsp; Red rim · clipped &nbsp; Slash · excluded</span>";
  }
  function choose() {
    const range = $("Range").value;
    const last = r,
      layer = $("Layer").value;
    r = items[+$("Design").value];
    const s = r.settings;
    const opts = layers
      .map((n, j) => [n, j])
      .filter(([, j]) => (j >= 8 ? s.method !== "Hall" : s.method !== "Coils"));
    menu("Layer", opts);
    $("Layer").value = opts.some(([, j]) => String(j) === layer)
      ? layer
      : s.method === "Coils"
        ? 10
        : 4;
    const before = $("Pair").value;
    menu("Pair", [
      ["Off", ""],
      ...items.map((v, j) => [v.name, j]).filter(([, j]) => items[j] !== r),
    ]);
    $("Pair").disabled = items.length < 2;
    if (before)
      $("Pair").value = items[+before] === r ? items.indexOf(last) : before;
    peer = items[$("Pair").value];
    $("Kind").textContent = {
      matched: "Matched path · offline prediction",
      manual: "Prescribed · coils off",
      closed: "Closed loop · " + r.result,
    }[group];
    $("Time").max = r.frames.length - 1;
    $("Setup").textContent = [
      r.bankAgeMs
        ? "Five banks · 4 ms span. Fit timestamp is scan end. First scan assumes stationary pre-roll. " +
          (s.timing === "stale"
            ? "Current from scan end applied to every bank."
            : "Current matched to each bank.") +
          (s.compensate ? " Estimated gain and height." : " Fixed fit.") +
          " Injected height change " +
          fmt(s.height) +
          " mm."
        : "",
      s.pitch
        ? fmt(s.pitch) +
          " mm grid · " +
          s.phase +
          " pitch offset · ±" +
          s.limit +
          " mT · " +
          s.noise +
          " mT noise · " +
          s.lsb +
          " mT step · " +
          s.residual * 100 +
          "% drive residual · " +
          s.height_error +
          " mm model bias · " +
          s.strength +
          "× magnet · " +
          s.drift +
          " mT/s drift."
        : "",
      s.method !== "Hall"
        ? "16.67 mm winding pitch · " +
          s.coil_noise +
          " µV noise · " +
          fmt(s.slew_residual * 100, 0) +
          "% switch residual."
        : "",
      s.method === "Coils" ? "Relative only. Initial position assumed." : "",
      r.sample * 1000 +
        " ms sampling · " +
        r.latency * 1000 +
        " ms nominal delay. Map shows latest acquisition. Markers use delivered data. Fit scores include accepted packets only. Parked outlines are illustrative.",
    ].join(" ");
    $("Actions").replaceChildren();
    const events = {
      ...r.events,
      "Tracking lost": r.summary.trip,
      "Data resumed": r.summary.recovered,
      "First clip": r.packets.find((p) => p.mask?.includes(2))?.t,
      Rejected: r.packets.find((p) => p.status === "rejected")?.t,
    };
    for (const [label, t] of Object.entries(events)) {
      if (t == null || label.includes("lost tracking")) continue;
      const btn = document.createElement("button");
      btn.textContent = label + " " + fmt(t, 3) + " s";
      btn.onclick = () => {
        const i = r.frames.findIndex((f) => f.t >= t);
        jump(i < 0 ? r.frames.length - 1 : i);
      };
      $("Actions").append(btn);
    }
    probes();
    if ([...$("Range").options].some((o) => o.value === range))
      $("Range").value = range;
    draw();
  }
  async function load() {
    stop();
    const id = ++ticket,
      item = catalog[$("Study").value];
    $("Design").disabled = $("Pair").disabled = true;
    $("Grid").inert = true;
    $("Footer").inert = true;
    $("Kind").textContent = "Loading…";
    try {
      const data = await read("runs/" + item.file);
      if (id !== ticket) return;
      items = data;
      group = item.group;
      if (!r?.bankAgeMs || !data[0].bankAgeMs) index = 0;
      menu(
        "Design",
        items.map((v, j) => [v.name, j]),
      );
      $("Design").disabled = items.length === 1;
      $("Pair").value = "";
      choose();
      $("Grid").inert = false;
      $("Footer").inert = false;
    } catch (e) {
      $("Kind").textContent = "Cannot open experiment";
      console.error(e);
    }
  }
  $("Open").onclick = async () => {
    pause();
    if (!catalog) {
      catalog = [
        ...(await read("runs/sensing.json")),
        ...(await read("runs/scans.json")),
      ];
      menu(
        "Study",
        catalog.map((v, i) => [
          { matched: "Compare", closed: "Feedback", manual: "Manual" }[
            v.group
          ] +
            " · " +
            v.label,
          i,
        ]),
      );
    }
    dlg.showModal();
    if (!r) await load();
    else draw();
  };
  $("Study").onchange = load;
  $("Design").onchange = choose;
  $("Pair").onchange = () => {
    peer = items[$("Pair").value];
    draw();
  };
  $("Point").onchange = draw;
  $("Layer").onchange = () => {
    const i = $("Point").selectedIndex,
      n = $("Point").length,
      scale = $("Range").value;
    probes();
    if (n === $("Point").length) {
      $("Point").selectedIndex = i;
      $("Range").value = scale;
    }
    draw();
  };
  for (const id of ["Range", "True", "Est", "Pred", "Gain"])
    $(id).onchange = draw;
  $("Time").oninput = (e) => jump(+e.target.value);
  $("Chart").onclick = (e) =>
    jump(
      Math.round((e.offsetX / $("Chart").clientWidth) * (r.frames.length - 1)),
    );
  $("Home").onclick = () => jump(0);
  $("Step").onclick = () => jump(index + 1);
  $("Back").onclick = () => jump(index - 1);
  $("Play").onclick = () => {
    if (anim) return stop();
    if (index === r.frames.length - 1) seek(0);
    let t = r.frames[index].t,
      prev = performance.now();
    $("Play").textContent = "Ⅱ";
    function tick(now) {
      t += (Math.max(0, now - prev) * $("Rate").value) / 1000;
      prev = now;
      while (index + 1 < r.frames.length && r.frames[index + 1].t <= t) index++;
      draw();
      if (index === r.frames.length - 1) stop();
      else anim = requestAnimationFrame(tick);
    }
    anim = requestAnimationFrame(tick);
  };
  dlg.onkeydown = (e) => {
    if (
      !r ||
      ["INPUT", "SELECT"].includes(e.target.tagName) ||
      $("Footer").inert
    )
      return;
    const name = {
      " ": "Play",
      ArrowLeft: "Back",
      ArrowRight: "Step",
      Home: "Home",
    }[e.key];
    if (name) {
      e.preventDefault();
      $(name).click();
    }
  };
  dlg.onclose = stop;
  $("Close").onclick = () => dlg.close();
  window.addEventListener("resize", draw);
}
