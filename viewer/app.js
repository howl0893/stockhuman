const { loadScene, select, setCamera, material, draw } =
  await import("scene").catch(async (e) => {
    console.warn(e);
    return import("flat");
  });
const $ = (id) => document.getElementById(id);
const option = (id, text, value) => $(id).add(new Option(text, value));
const fmt = (n, d = 2) => (!Number.isFinite(n) ? "—" : n.toFixed(d));
const norm = (v) => Math.hypot(...v);
const xyz = (v) => v.map((x) => fmt(x, 1)).join(" / ");
const names = {
  P: "Pawn",
  N: "Knight",
  B: "Bishop",
  R: "Rook",
  Q: "Queen",
  K: "King",
};
const row = (a, b, large = false) =>
  '<div class="metric ' +
  (large ? "big" : "") +
  '"><span>' +
  a +
  "</span><strong>" +
  b +
  "</strong></div>";
const elapsed = (run, t) => {
  let a = run.frames,
    lo = 0,
    hi = a.length;
  while (lo + 1 < hi) {
    let m = (lo + hi) >> 1;
    if (a[m].t > t) hi = m;
    else lo = m;
  }
  return lo;
};
const available =
  window.readLocal ||
  (async (url) => {
    const r = await fetch(url);
    if (!r.ok) throw Error("Missing replay");
    return r.json();
  });
const runs = [
  ...(await available("runs/index.json")),
  ...(await available("runs/sequences.json")),
  ...(await available("runs/powered.json")),
  ...(await available("runs/coverage.json")),
  ...(await available("runs/review.json")),
  ...(await available("runs/matched.json")),
  ...(await available("runs/gap.json")),
  ...(await available("runs/feedback.json")),
];
let sequence = null,
  legs = [],
  current = 0;
const isLine = (r) => r?.schema === "stockhuman/sequence1";
let run,
  comparison,
  ref,
  index = 0,
  playing = false,
  time = 0,
  selected = 0,
  signal = 0,
  coil = 0,
  tick = 0,
  token = 0;
let mode = "Engineering";
const depth = (i) => 0.45 * Math.floor(i / 2) + 0.2 * (i % 2);
for (let i = 0; i < 8; i++)
  option("layer", "L" + (i + 1) + " · " + depth(i).toFixed(2) + " mm", i);
const label = (r, i) => String(i + 1).padStart(2, "0") + "   " + r.config.name;
function add(r, i) {
  const groups = {
    0: "Movement & control",
    12: "Crowding & limits",
    24: "Tuning & architecture",
    38: "Openings & recovery",
    46: "Battery & power",
    52: "Storage & castling",
    56: "Supply transients",
    58: "Matched routes",
    61: "Gap & load",
    63: "Breakaway & sensing",
    66: "Imported runs",
  };
  for (const id of ["scenario", "compare"]) {
    const menu = $(id);
    if (groups[i]) {
      const group = document.createElement("optgroup");
      group.label = groups[i];
      menu.append(group);
    }
    menu.lastElementChild.append(new Option(label(r, i), i));
  }
}
option("compare", "No overlay", "");
runs.forEach(add);
const notice = (text) => {
  $("message").hidden = false;
  $("message").textContent = text;
  setTimeout(() => ($("message").hidden = true), 4800);
};
const forward = (v, r, side = false) => {
  const dx = r.goal[0] - r.start[0],
    dy = r.goal[1] - r.start[1];
  return (
    (side ? v[0] * dy - v[1] * dx : v[0] * dx + v[1] * dy) / Math.hypot(dx, dy)
  );
};
const signals = [
  ["Speed", "mm/s", (f) => norm(f.v[0])],
  ["Target distance", "mm", (f) => f.error],
  ["Acceleration", "m/s²", (f) => norm(f.a[0]) / 1000],
  ["Forward force", "mN", (f, r) => forward(f.f[0], r)],
  ["Lateral force", "mN", (f, r) => forward(f.f[0], r, true)],
  ["Vertical force", "mN", (f) => f.f[0][2]],
  ["Friction", "mN", (f) => norm(f.fr[0])],
  ["Copper loss", "W", (f) => f.power],
  ["Energy", "J", (f, r) => (r.energyBefore || 0) + f.energy],
  ["Winding peak", "°C", (f, r) => Math.max(r.tempBefore || 0, ...f.temp)],
  ["Neighbor drift", "mm", (f) => f.drift],
  ["Clearance", "mm", (f) => f.clear],
  ["Contact use", "%", (f) => 100 * Math.max(...f.util)],
  ["Coil current", "A", (f) => f.amps[coil] ?? null],
  ["Normal force", "mN", (f) => f.load[0]],
  ["Forward velocity", "mm/s", (f, r) => forward(f.v[0], r)],
  ["Momentum", "g m/s", (f, r) => (norm(f.v[0]) * r.props[0][2]) / 1000],
  [
    "Active coils",
    "sites",
    (f) => f.amps.filter((a) => Math.abs(a) > 0.0001).length,
  ],
  [
    "Tracking error",
    "mm",
    (f) => Math.hypot(f.x[0][0] - f.target[0], f.x[0][1] - f.target[1]),
  ],
];
signals.push(
  ["Battery power", "W", (f) => f.battery?.watts ?? null],
  ["Pack voltage", "V", (f) => f.battery?.voltage ?? null],
  ["Pack current", "A", (f) => f.battery?.current ?? null],
  ["Charge", "%", (f) => (f.battery ? f.battery.soc * 100 : null)],
  ["Rail", "V", (f) => f.battery?.rail ?? null],
  ["Net pack energy", "Wh", (f) => f.battery?.used ?? null],
);
signals.push([
  "Sensor error · offline",
  "mm",
  (f, r) => r.sensorSamples?.get(Math.round(f.t * 1000)) ?? null,
]);
signals.push([
  "Observation age",
  "ms",
  (f) =>
    f.observation?.stamp == null ? null : 1000 * (f.t - f.observation.stamp),
]);
signals.forEach(([s], i) => option("signal", s, i));
function playable(r) {
  if (!isLine(r)) return valid(r);
  return (
    r.source === "simulation" &&
    typeof r.config?.name === "string" &&
    Number.isInteger(r.metrics?.requested) &&
    Array.isArray(r.moves) &&
    r.moves.every(
      (m) =>
        typeof m.san === "string" &&
        Array.isArray(m.steps) &&
        m.steps.every(
          (s) =>
            valid(s) &&
            Array.isArray(s.ids) &&
            [s.energyBefore, s.timeBefore, s.tempBefore].every(Number.isFinite),
        ),
    ) &&
    r.moves.some((m) => m.steps.length)
  );
}
function valid(r) {
  const ok = (v, n) =>
    Array.isArray(v) && v.length === n && v.every(Number.isFinite);
  if (
    !r ||
    r.schema !== "stockhuman/1" ||
    !Array.isArray(r.frames) ||
    !r.frames.length ||
    !r.props?.length ||
    r.props.length > 64 ||
    typeof r.pieces !== "string" ||
    !/^[pbnrqk]+$/i.test(r.pieces) ||
    r.props.length !== r.pieces.length ||
    !r.props.every((v) => ok(v, 4)) ||
    !ok(r.start, 2) ||
    !ok(r.goal, 2) ||
    !r.sites?.length ||
    r.sites.length > 512 ||
    !r.sites.every((v) => ok(v, 2)) ||
    !ok(r.layers, r.sites.length) ||
    r.layers.some((v) => ![0, 1, 2, 3].includes(v)) ||
    ![2, 3].includes(r.config?.div) ||
    !r.metrics ||
    !r.events ||
    !["pass", "fail", "invalid"].includes(r.metrics.status) ||
    !Object.values(r.events).every(Number.isFinite) ||
    r.windings?.length !== 2 ||
    !r.windings.every((p) => p.length < 20000 && p.every((v) => ok(v, 2)))
  )
    return false;
  return r.frames.every(
    (f, i) =>
      Number.isFinite(f.t) &&
      (f.battery === undefined ||
        (f.battery &&
          ok(f.battery.temperatures, 6) &&
          [
            f.battery.soc,
            f.battery.voltage,
            f.battery.watts,
            f.battery.current,
            f.battery.used,
            f.battery.remaining,
          ].every(Number.isFinite))) &&
      (!i ? f.t === 0 : f.t > r.frames[i - 1].t) &&
      ["x", "v", "a", "f", "fr"].every(
        (k) =>
          f[k]?.length === r.props.length &&
          f[k].every((v) => ok(v, k === "f" ? 5 : 2)),
      ) &&
      ["load", "util", "stuck"].every((k) => ok(f[k], r.props.length)) &&
      ok(f.target, 2) &&
      ok(f.amps, r.sites.length) &&
      ok(f.temp, r.sites.length) &&
      [f.error, f.energy, f.power, f.drift].every(Number.isFinite),
  );
}
async function get(i) {
  const item = runs[i];
  const result = item.run || (await available("runs/" + item.file));
  if (item.file === "power1.json")
    result.localization = await available("runs/localization.json");
  if (result.localization) {
    Object.defineProperty(result, "sensorSamples", {
      value: new Map(
        result.localization.samples.map((s) => [
          Math.round(s.t * 1000),
          s.error,
        ]),
      ),
      configurable: true,
    });
  }
  if (!playable(result)) throw Error("Invalid Stockhuman v1 data");
  return result;
}
function play(state) {
  playing = state;
  tick = performance.now();
  $("play").textContent = playing ? "Ⅱ" : "▶";
}
function seek(j) {
  if (!run) return;
  play(false);
  index = Math.min(run.frames.length - 1, Math.max(0, j));
  time = run.frames[index].t;
  render(true);
}
function modeChange(name) {
  mode = name;
  document.body.dataset.mode = name;
  for (let el of $("modes").children)
    el.classList.toggle("on", el.textContent === name);
  for (const el of $("modes").children)
    el.setAttribute("aria-pressed", String(el.textContent === name));
  document.querySelector(".scroll").scrollTop = 0;
  if (name === "Experience") {
    $("speed").value = 1;
    $("camera").value = "Low angle";
  } else if ($("camera").value === "Low angle")
    $("camera").value = "Perspective";
  if (run) {
    setCamera();
    render(true);
  }
}
for (const el of $("modes").children)
  el.onclick = () => modeChange(el.textContent);
async function load(i) {
  const id = ++token;
  play(false);
  const data = await get(i);
  if (id !== token) return;
  comparison = null;
  $("compare").value = "";
  sequence = isLine(data) ? data : null;
  $("sequence").hidden = !sequence;
  $("plies").replaceChildren();
  legs = [];
  if (sequence) {
    sequence.moves.forEach((m, i) => {
      const first = legs.length;
      m.steps.forEach((s, j) => legs.push({ s, i, j, m }));
      const button = document.createElement("button");
      button.textContent = i + 1 + "  " + m.san;
      button.title = m.reason || m.steps.length + " physical legs";
      if (m.status !== "pass") button.className = "failed";
      button.onclick = () => {
        const failed = m.steps.findIndex((s) => s.metrics.status !== "pass");
        if (failed >= 0) {
          show(first + failed);
          const times = Object.values(run.events);
          if (times.length) seek(elapsed(run, Math.min(...times)));
        } else if (m.steps.length) show(first);
        else notice(m.reason || "Blocked");
      };
      $("plies").append(button);
    });
  }
  show(0, data);
}
$("prevLeg").onclick = () => show(current - 1);
$("nextLeg").onclick = () => show(current + 1);
function centerPly() {
  const strip = $("plies"),
    btn = strip.querySelector(".current");
  if (btn)
    strip.scrollLeft =
      btn.offsetLeft - (strip.clientWidth - btn.clientWidth) / 2;
}
new ResizeObserver(centerPly).observe($("plies"));
function show(k, single = null, auto = false) {
  current = k;
  if (sequence) {
    const { s, i, j, m } = legs[k];
    run = s;
    const last = sequence.moves.at(-1);
    $("leg").textContent =
      "Leg " +
      (j + 1) +
      "/" +
      m.planned +
      " · " +
      s.task +
      " · ID " +
      s.ids[0] +
      "  ·  " +
      sequence.metrics.completed +
      "/" +
      sequence.metrics.requested +
      " plies confirmed at end" +
      (last.reason ? " · " + last.san + " stopped — " + last.reason : "");
    $("prevLeg").disabled = !k;
    $("nextLeg").disabled = k === legs.length - 1;
    [...$("plies").children].forEach((b, n) =>
      b.classList.toggle("current", n === i),
    );
    centerPly();
  } else run = single;
  selected = coil = 0;
  $("object").replaceChildren();
  run.props.forEach((_, j) => {
    const k = run.pieces[j],
      p = run.frames[0].x[j];
    option(
      "object",
      (j ? "" : "● ") +
        (k === k.toUpperCase() ? "White " : "Black ") +
        names[k.toUpperCase()] +
        " · " +
        (run.ids
          ? "ID " + run.ids[j]
          : String.fromCharCode(65 + Math.round(p[0] / 50)) +
            (1 + Math.round(p[1] / 50))),
      j,
    );
  });
  run.sites.forEach((p, j) =>
    option("object", "Coil " + (j + 1) + " · " + xyz(p), j + run.props.length),
  );
  $("timeline").max = run.frames.length - 1;
  $("end").textContent = fmt(run.frames.at(-1).t, 3) + " s";
  const m = run.metrics,
    c = run.config;
  const laneColumns =
    Math.floor((375 * c.div) / 50) - Math.ceil((225 * c.div) / 50) + 1;
  const extras = c.ring === "castle" ? 2 * c.div * laneColumns : 0;
  $("coverage").textContent =
    "500 mm · 400 mm playing area · " +
    (extras +
      ((7 + (c.ring ? 2 : 0)) * c.div + 1) *
        ((c.ring === true ? 9 : 7) * c.div + 1)) +
    " array sites" +
    (extras
      ? " · kingside lanes"
      : c.ring === "sides"
        ? " · side strips"
        : c.ring
          ? " including perimeter"
          : " · unpowered border");
  const localization = signals.length - 2;
  $("signal").options[localization + 1].hidden = !run.tracking;
  if (!run.tracking && signal === localization + 1)
    $("signal").value = signal = 0;
  $("signal").options[localization].hidden = !run.localization;
  if (!run.localization && signal === localization)
    $("signal").value = signal = 0;
  for (let i = 19; i < localization; i++)
    $("signal").options[i].hidden = !run.frames[0].battery;
  if (!run.frames[0].battery && signal >= 19) $("signal").value = signal = 0;
  $("badge").textContent =
    m.status === "pass"
      ? sequence
        ? "Leg pass"
        : "Sim pass"
      : m.status === "invalid"
        ? "Stopped"
        : sequence
          ? "Leg fail"
          : "Sim fail";
  $("badge").className = m.status === "pass" ? "" : "bad";
  $("events").replaceChildren();
  for (const [text, t] of Object.entries(run.events)) {
    const el = document.createElement("button");
    el.textContent = "↗  " + text + "  ·  " + fmt(t, 3) + " s";
    el.onclick = () => seek(elapsed(run, t));
    $("events").append(el);
  }
  const critical = run.ids?.indexOf(m.criticalId) ?? -1;
  $("critical").hidden = critical < 1;
  if (critical > 0) {
    $("critical").textContent =
      "Inspect " +
      m.criticalId +
      " · min reserve " +
      fmt(m.parkedReserve) +
      " mN";
    $("critical").onclick = () => {
      $("object").value = critical;
      $("object").onchange();
      seek(elapsed(run, m.reserveTime));
    };
  }
  document.querySelector(".scroll").scrollTop = 0;
  $("outcome").innerHTML =
    row("Endpoint error", fmt(m.error) + " mm", true) +
    row("Peak cross-track", fmt(m.lateral) + " mm") +
    row(
      "Peak / final drift",
      fmt(m.peakDrift) + " / " + fmt(m.finalDrift) + " mm",
    ) +
    row("Parked reserve", fmt(m.parkedReserve) + " mN") +
    row("Peak support use", fmt(100 * m.support, 1) + "%") +
    row("Minimum gap", fmt(m.clearance) + " mm") +
    row("Unpowered drift", fmt(m.offDrift, 3) + " mm") +
    row("Below restart force", fmt(m.inertiaMM) + " mm") +
    row("Magnetic braking", fmt(1000 * m.brakingJ, 3) + " mJ") +
    row("End speed", fmt(m.finalSpeed) + " mm/s") +
    row("Peak copper loss", fmt(m.peakPower) + " W");
  if (Number.isFinite(m.breakaways))
    $("outcome").innerHTML +=
      row("Launches", fmt(m.breakaways, 0)) +
      row("Overshoot", fmt(m.overshoot) + " mm") +
      row("Reverse travel", fmt(m.backtrack) + " mm") +
      row("Continuous rest", fmt(m.continuousRest, 3) + " s");
  if (run.tracking) {
    const t = run.tracking;
    $("outcome").innerHTML +=
      row("Fit error · p95", fmt(t.p95, 3) + " mm") +
      row("Clipped readings", fmt(t.clipped, 0)) +
      row("Rejected fits", fmt(t.rejected, 0)) +
      row("Longest data age", fmt(t.maxAge * 1000, 0) + " ms");
    if (Number.isFinite(t.reacquired)) {
      const btn = document.createElement("button");
      btn.textContent = "Position recovered · " + fmt(t.reacquired, 3) + " s";
      btn.onclick = () =>
        seek(run.frames.findIndex((f) => f.t >= t.reacquired));
      $("outcome").append(btn);
    }
  }
  $("params").replaceChildren();
  $("sensorNote").hidden = !run.localization;
  for (const [k, v] of Object.entries({
    ...c,
    ...(run.supplyModel || {}),
    ...(run.probe || {}),
  })) {
    const d = document.createElement("div");
    d.className = "metric";
    const s = document.createElement("strong");
    s.textContent = String(v);
    d.append(k, s);
    $("params").append(d);
  }
  const customField = c.compact_winding || (c.turn_pitch ?? 0.475) !== 0.475;
  $("heat").disabled = c.gap !== 2.7 || customField || $("camera").disabled;
  $("heat").checked = false;
  $("lines").disabled = !!customField || $("camera").disabled;
  if (customField) $("lines").checked = false;
  for (const opt of $("layer").options)
    opt.disabled = !!c.compact_winding && +opt.value >= 4;
  if ($("layer").selectedOptions[0].disabled) $("layer").value = -1;
  alignReference();
  loadScene(run, auto);
  seek(0);
}
$("scenario").onchange = () =>
  load(+$("scenario").value).catch((e) => notice(e.message));
$("object").onchange = () => {
  selected = +$("object").value;
  select(selected);
  if (selected >= run.props.length) {
    coil = selected - run.props.length;
    $("xray").checked = true;
    $("layer").value = -1;
    $("signal").value = signal = 13;
  }
  render(true);
};
$("compare").onchange = async () => {
  const id = $("compare").value;
  const data = id === "" ? null : await get(+id);
  if (id !== $("compare").value) return;
  comparison = data;
  alignReference();
  render(true);
};
function alignReference() {
  ref = comparison;
  if (isLine(comparison)) {
    const leg = legs[current];
    const move = leg && comparison.moves[leg.i];
    ref =
      move && move.before === leg.m.before && move.uci === leg.m.uci
        ? move.steps.find(
            (r) =>
              r.task === run.task &&
              r.ids[0] === run.ids[0] &&
              Math.hypot(...r.goal.map((v, i) => v - run.goal[i])) < 0.01,
          )
        : null;
    if (!ref) {
      $("diff").textContent =
        "No matching physical target for this leg. Sequence total " +
        fmt(comparison.metrics.energy) +
        " J.";
      return;
    }
  }
  $("diff").textContent = ref
    ? (run.context && ref.context
        ? "First storage legs · reserve " +
          fmt(run.metrics.parkedReserve) +
          " vs " +
          fmt(ref.metrics.parkedReserve) +
          " mN. "
        : "") +
      "Orange marks the reference mover at equal elapsed time. Endpoint " +
      fmt(ref.metrics.error) +
      " mm · " +
      fmt(ref.metrics.energy) +
      " J." +
      (isLine(comparison)
        ? " Reference sequence " + fmt(comparison.metrics.energy) + " J."
        : "")
    : "";
}
$("import").onclick = () => $("file").click();
$("file").onchange = async (e) => {
  try {
    const obj = JSON.parse(await e.target.files[0].text());
    if (!playable(obj)) throw Error("Invalid file");
    const i = runs.length;
    runs.push({ ...obj, run: obj });
    add(obj, i);
    $("scenario").value = i;
    await load(i);
  } catch {
    notice("Expected simulation JSON with at least one recorded leg.");
  }
  e.target.value = "";
};
$("export").onclick = () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(sequence || run)], { type: "application/json" }),
  );
  a.download = "stockhuman-" + $("scenario").value + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 3000);
};
$("home").onclick = () => {
  $("camera").value = "Perspective";
  setCamera();
};
$("camera").onchange = setCamera;
$("focus").onclick = () => {
  $("camera").value = "Detail";
  setCamera();
};
$("play").onclick = () => {
  if (index === run.frames.length - 1)
    sequence ? show((current + 1) % legs.length) : seek(0);
  play(!playing);
};
$("restart").onclick = () => (sequence ? show(0) : seek(0));
$("back").onclick = () => seek(index - 1);
$("step").onclick = () => seek(index + 1);
$("timeline").oninput = (e) => seek(+e.target.value);
$("signal").onchange = (e) => {
  signal = +e.target.value;
  render(true);
};
for (let id of [
  "xray",
  "paths",
  "vectors",
  "parts",
  "bounds",
  "heat",
  "lines",
  "ghost",
  "scale",
  "layer",
  "wood",
  "finish",
]) {
  $(id).onchange = () => {
    if (id === "layer") $("xray").checked = true;
    if (id === "wood" || id === "finish") material();
    render(true);
  };
}
document.onkeydown = (e) => {
  if (
    $("senseLab").open ||
    $("powerLab").open ||
    !run ||
    ["INPUT", "SELECT"].includes(e.target.tagName)
  )
    return;
  const id = {
    " ": "play",
    ArrowLeft: "back",
    ArrowRight: "step",
    Home: "restart",
  }[e.key];
  if (id) {
    e.preventDefault();
    $(id).click();
  }
};
function inspect(f) {
  let i = selected,
    r = run;
  if (i >= r.props.length) {
    const j = i - r.props.length,
      amps = f.amps[j],
      l = r.layers[j] * 2;
    const atRest = f.x.findIndex(
      (p, k) =>
        k > 0 && Math.hypot(p[0] - r.sites[j][0], p[1] - r.sites[j][1]) < 3,
    );
    return (
      row("Coil " + (j + 1), fmt(amps, 3) + " A", true) +
      row(
        "Polarity",
        Math.abs(amps) < 0.001 ? "Idle" : amps > 0 ? "Attract" : "Repel",
      ) +
      (atRest > 0 && amps > 0 ? row("Location", "Under neighbor") : "") +
      row("Copper pair", "L" + (l + 1) + " / L" + (l + 2)) +
      row("Position", xyz(r.sites[j]) + " mm") +
      row("Estimated winding", fmt(f.temp[j]) + " °C") +
      row("Cold resistance", fmt(r.resistance) + " Ω")
    );
  }
  const a = f.f[i],
    t = f.stuck[i],
    p = r.props[i];
  const mode = t
    ? "Stuck / rest"
    : a[0] * f.v[i][0] + a[1] * f.v[i][1] < 0
      ? "Magnetic braking"
      : "Sliding";
  const drive = f.amps
    .map((value, j) => ({ value, j }))
    .sort((a, b) => Math.abs(b.value) - Math.abs(a.value))[0];
  return (
    row("Speed", fmt(norm(f.v[i]), 1) + " mm/s", true) +
    row("State", mode) +
    row("Position · X / Y", xyz(f.x[i]) + " mm") +
    row("Acceleration", fmt(norm(f.a[i]) / 1000) + " m/s²") +
    row(
      "Mass · height · base",
      fmt(p[2], 1) + " g · " + p[0] + " / " + p[1] + " mm",
    ) +
    row(
      "Force · F / L / Z",
      xyz([forward(a, r), forward(a, r, true), a[2]]) + " mN",
    ) +
    row(
      t ? "Static friction" : "Sliding friction",
      fmt(norm(f.fr[i])) + " mN",
    ) +
    row("Normal load", fmt(f.load[i]) + " mN") +
    row("Support margin", fmt(100 * (1 - f.util[i]), 1) + " %") +
    row("Magnetic torque", fmt(norm(a.slice(3))) + " mN·mm") +
    row(
      "Strongest coil",
      Math.abs(drive.value) > 0.001
        ? "C" + (drive.j + 1) + " · " + fmt(drive.value, 3) + " A"
        : "Off",
    )
  );
}
function chart(f) {
  const c = $("chart"),
    w = c.clientWidth,
    h = c.clientHeight;
  if (!w) return;
  const ctx = c.getContext("2d"),
    ratio = devicePixelRatio;
  if (c.width !== Math.round(w * ratio) || c.height !== Math.round(h * ratio)) {
    c.width = w * ratio;
    c.height = h * ratio;
  }
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.clearRect(0, 0, w, h);
  const [, unit, val] = signals[signal];
  const end = run.frames.at(-1).t;
  const values = [
    ...run.frames.map((f) => val(f, run)),
    ...(ref
      ? ref.frames.filter((f) => f.t <= end).map((f) => val(f, ref))
      : []),
  ].filter(Number.isFinite);
  let lo = Math.min(...values, 0),
    hi = Math.max(...values, 0);
  if (hi === lo) hi += 1;
  const X = (t) => 40 + ((w - 52) * t) / end,
    Y = (v) => 8 + ((h - 31) * (hi - v)) / (hi - lo);
  ctx.font = "10px monospace";
  ctx.textAlign = "right";
  for (let k = 0; k < 3; k++) {
    let v = lo + (k * (hi - lo)) / 2;
    ctx.fillStyle = "#657a77";
    ctx.fillText(v.toFixed(hi - lo < 10 ? 2 : 0), 35, Y(v) + 4);
    ctx.fillStyle = "#e1e6e3";
    ctx.fillRect(40, Y(v), w - 52, 1);
  }
  for (let k = 0; k <= 4; k++) {
    ctx.fillStyle = "#657a77";
    ctx.fillText(fmt((end * k) / 4, 2), X((end * k) / 4) + 8, h - 5);
  }
  function trace(r, color) {
    ctx.beginPath();
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.65;
    for (let s of r.frames) {
      let v = val(s, r);
      if (s.t > end) break;
      if (v == null) continue;
      ctx.lineTo(X(s.t), Y(v));
    }
    ctx.stroke();
  }
  if (ref) trace(ref, "#d8843c");
  trace(run, "#068375");
  ctx.fillStyle = "#d54a29";
  for (let t of Object.values(run.events)) ctx.fillRect(X(t) - 1, 4, 2, h - 23);
  ctx.fillStyle = "#132f32";
  ctx.fillRect(X(f.t), 1, 1, h - 20);
  if (val(f, run) != null) {
    ctx.beginPath();
    ctx.arc(X(f.t), Y(val(f, run)), 4, 0, 7);
    ctx.fill();
  }
  $("reading").textContent = fmt(val(f, run), 2) + " " + unit;
  $("reference").textContent =
    ref && f.t <= ref.frames.at(-1).t
      ? "Ref " + fmt(val(ref.frames[elapsed(ref, f.t)], ref)) + " " + unit
      : "";
}
$("chart").onpointerdown = (e) => {
  e.target.setPointerCapture(e.pointerId);
  scrub(e);
};
$("chart").onpointermove = (e) => {
  if (e.buttons) scrub(e);
};
function scrub(e) {
  seek(
    elapsed(
      run,
      ((e.offsetX - 40) / ($("chart").clientWidth - 52)) * run.frames.at(-1).t,
    ),
  );
}
function render(refresh) {
  if (!run) return;
  const f = run.frames[index],
    other =
      ref && f.t <= ref.frames.at(-1).t ? ref.frames[elapsed(ref, f.t)] : null;
  draw(f, other, refresh);
  if (sequence)
    $("totals").textContent =
      "Σ  " +
      fmt(run.timeBefore + f.t, 2) +
      " s  ·  " +
      fmt(run.energyBefore + f.energy) +
      " J copper  ·  " +
      fmt(Math.max(run.tempBefore, ...f.temp)) +
      " °C hottest";
  electric(f.battery);
  $("timeline").value = index;
  $("time").textContent = fmt(f.t, 3) + " s";

  $("metrics").innerHTML =
    (f.observation
      ? row(
          "Feedback",
          f.observation.enabled
            ? "Tracking"
            : f.observation.stamp == null
              ? "Acquiring"
              : "Drive inhibited",
        )
      : "") +
    inspect(f) +
    row(
      "Active sites",
      f.amps.filter((a) => Math.abs(a) > 0.0001).length +
        " / " +
        run.sites.length,
    ) +
    row("Power · energy", fmt(f.power) + " W · " + fmt(f.energy) + " J");
  const tags = [];
  const key = (c, t) => tags.push('<b style="background:' + c + '"></b>' + t);
  if ($("paths").checked) {
    key("#263b3e", "Plan");
    key("#00aa8c", "Actual");
  }
  if ($("xray").checked || $("heat").checked) {
    key("#ff7437", "+");
    key("#37aaff", "−");
  }
  if (+$("scale").value !== 1) key("#e44c2b", "Drift ×" + $("scale").value);
  if (other) key("#df8a33", "Reference");
  $("legend").innerHTML = tags.join("");
  $("layerNote").textContent = [
    $("lines").checked
      ? "Single-coil XZ section · selected or strongest site · shape only."
      : "",
    $("parts").checked ? "Gold COM · Blue magnet (+Z) · Green support." : "",
    $("vectors").checked ? "Orange arrows · 0.85 mm/mN." : "",
    $("xray").checked
      ? "Copper outlines · current brightness illustrative."
      : "",
    $("heat").checked ? "Coil Bz at magnet center · ±1.88 mT saturation." : "",
    $("bounds").checked ? "Orange rings · base diameters." : "",
  ]
    .filter(Boolean)
    .join(" ");
  chart(f);
}
new ResizeObserver(() => {
  if (run) chart(run.frames[index]);
}).observe($("chart"));
function loop(now) {
  if (run) {
    if (playing) {
      time += (now - tick) * 0.001 * +$("speed").value;
      tick = now;
      const j = elapsed(run, time);
      if (j !== index) {
        index = j;
        render(false);
      }
      if (j === run.frames.length - 1) {
        if (sequence && current + 1 < legs.length) {
          show(current + 1, null, true);
          play(true);
        } else play(false);
      }
    }
    draw(
      run.frames[index],
      ref && run.frames[index].t <= ref.frames.at(-1).t
        ? ref.frames[elapsed(ref, run.frames[index].t)]
        : null,
    );
  }
  requestAnimationFrame(loop);
}
import { setup as setupSensing } from "sense";
setupSensing(available, () => play(false));
import { setup as setupPower, electric } from "power";
setupPower(
  available,
  () => play(false),
  () => render(true),
);
modeChange("Engineering");
await load(0);
requestAnimationFrame(loop);
