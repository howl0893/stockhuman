// Display only. Time series and enclosure feasibility come from Python.
const $ = (id) => document.getElementById(id);
const fmt = (v, d = 2) => (Number.isFinite(v) ? v.toFixed(d) : "—");
let expanded = false,
  lastBattery;
$("cell").onclick = () => {
  expanded = !expanded;
  electric(lastBattery);
};
export function electric(b) {
  lastBattery = b;
  $("cell").hidden = !b || !$("batteryVisible").checked;
  $("electrical").hidden = !b;
  if (!b) return;
  const low = b.soc <= 0.2;
  $("cell").classList.toggle("low", low || !!b.fault);
  $("cell").textContent =
    (b.fault ? "Trip · " : b.charging ? "Charging · " : low ? "Low · " : "") +
    fmt(100 * b.soc, 1) +
    "%" +
    (expanded ? " · " + fmt(b.voltage) + " V · " + fmt(b.watts) + " W" : "");
  const t = b.temperatures || [];
  const rows = [
    ["Usable energy", fmt(b.remaining) + " Wh"],
    ["At 0.8 W reference", fmt(b.referenceHours, 1) + " h"],
    ["Demand / available", fmt(b.input) + " / " + fmt(b.limit) + " W"],
    ["OCV → terminal", fmt(b.ocv) + " → " + fmt(b.voltage) + " V"],
    ["Current", fmt(b.current) + " A"],
    ["Pack / peak", fmt(b.watts) + " / " + fmt(b.peak) + " W"],
    ["Net depletion", fmt(b.used, 6) + " Wh"],
    ["Actuator rail", fmt(b.rail) + " V"],
    ...(b.capUF
      ? [
          ["Link · " + fmt(b.capUF, 0) + " µF", fmt(1000 * b.bufferJ) + " mJ"],
          ["Source / load", fmt(b.sourceW) + " / " + fmt(b.loadW) + " W"],
          ["Predicted next rail", fmt(b.nextRail, 3) + " V"],
        ]
      : []),
    ["Copper / driver", fmt(b.copper) + " / " + fmt(b.driver) + " W"],
    [
      "Conversion",
      fmt(b.converter) + " W · " + fmt(100 * b.efficiency, 1) + "%",
    ],
    ["Compute / sense", fmt(b.compute) + " / " + fmt(b.sensing) + " W"],
    ["Aux / cell loss", fmt(b.aux, 3) + " / " + fmt(b.cellLoss, 3) + " W"],
    ["External", fmt(b.external) + " W"],
    ["Negative exchange", fmt(1000 * b.returnedJ, 3) + " mJ"],
    ["Pack / processor", fmt(t[3]) + " / " + fmt(t[4]) + " °C"],
    ["PCB / driver", fmt(t[1]) + " / " + fmt(t[2]) + " °C"],
  ];
  $("electrical").innerHTML =
    "<h3>Supply · simulation</h3>" +
    (b.fault
      ? '<p class="warn">Rejected demand · no further dynamics</p>'
      : "") +
    rows
      .map(
        ([k, v]) =>
          '<div class="metric"><span>' +
          k +
          "</span><strong>" +
          v +
          "</strong></div>",
      )
      .join("");
}
const lab = $("powerLab");
let data,
  layout,
  active = false,
  then = 0;
const add = (id, label, i) => $(id).add(new Option(label, i));
export function setup(available, pause, refresh) {
  $("batteryVisible").onchange = refresh;
  $("thickness").onchange = refresh;
  $("seated").onclick = () => {
    $("camera").value = "Low angle";
    $("camera").dispatchEvent(new Event("change"));
  };
  $("closePower").onclick = () => lab.close();
  lab.onclose = () => stop();
  $("energyLab").onclick = async () => {
    pause();
    if (!data) {
      [data, layout] = await Promise.all([
        available("runs/endurance.json"),
        available("runs/packaging.json"),
      ]);
      data.forEach((d, i) => {
        add("profileA", d.name, i);
        add("profileB", d.name, i);
      });
      $("profileB").value = 5;
      $("sizeCopy").innerHTML = $("thickness").innerHTML;
    }
    $("sizeCopy").value = $("thickness").value;
    lab.showModal();
    reset();
    stack();
  };
  $("sizeCopy").onchange = () => {
    $("thickness").value = $("sizeCopy").value;
    refresh();
    stack();
  };
}
function stack() {
  const x = layout.shapes.find(
    (s) =>
      s.target === +$("sizeCopy").value &&
      s.location === $("placement").value &&
      s.wh === +$("packSize").value,
  );
  const bars = Object.entries({
    ...layout.layers,
    service: 11.5,
    spare: Math.max(0, x.available),
  });
  $("stack").replaceChildren();
  for (const [key, value] of bars) {
    const el = document.createElement("div");
    el.style.flex = value;
    el.style.background =
      key === "service"
        ? "#118773"
        : key === "spare"
          ? "#d7e1e0"
          : key === "wood"
            ? "#ac7447"
            : "#69818a";
    el.title = key + " · " + value + " mm";
    $("stack").append(el);
  }
  $("space").textContent =
    (x.fit ? "Fits assumed envelope" : "Outside envelope") +
    " · " +
    fmt(x.available, 1) +
    " mm spare · " +
    fmt(x.length, 0) +
    " × " +
    x.width +
    " × 8 mm pack · " +
    fmt(x.mass_kg) +
    " kg board · " +
    fmt(x.offset_mm, 1) +
    " mm balance offset. Green includes service space. 420 mm length limit. Concept only.";
  $("space").classList.toggle("warn", !x.fit);
}
for (const id of ["placement", "packSize"]) $(id).onchange = stack;
const current = () => data[+$("profileA").value];
const span = (s) => s.samples.at(-1).t;
const point = (s, t) => {
  let i = 0,
    j = s.samples.length;
  while (i + 1 < j) {
    const m = (i + j) >> 1;
    if (s.samples[m].t <= t) i = m;
    else j = m;
  }
  return s.samples[i];
};
function reset() {
  stop();
  $("hours").max = span(current());
  $("hours").value = 0;
  draw();
}
function stop() {
  active = false;
  $("fast").textContent = "Play";
}
$("profileA").onchange = reset;
$("profileB").onchange = $("powerSignal").onchange = () => draw();
$("hours").oninput = () => {
  stop();
  draw();
};
$("longChart").onclick = (e) => {
  stop();
  $("hours").value =
    ((e.offsetX - 40) / ($("longChart").clientWidth - 55)) * span(current());
  draw();
};
$("fast").onclick = () => {
  if (active) {
    stop();
    return;
  }
  active = true;
  then = performance.now();
  $("fast").textContent = "Pause";
  if (+$("hours").value >= span(current())) $("hours").value = 0;
  requestAnimationFrame(tick);
};
function tick(now) {
  if (!active) return;
  $("hours").value =
    +$("hours").value + (now - then) * 0.001 * +$("factor").value;
  then = now;
  draw();
  if (+$("hours").value >= span(current())) stop();
  else requestAnimationFrame(tick);
}
function draw() {
  if (!lab.open || !data) return;
  const a = current(),
    b = data[+$("profileB").value],
    t = +$("hours").value,
    f = point(a, t),
    duration = span(a) || 1;
  const metric = $("powerSignal").selectedIndex;
  const val = (x) =>
    [
      100 * x.soc,
      x.watts,
      x.used,
      x.temperatures[3],
      x.temperatures[4],
      x.temperatures[5],
      x.temperatures[0],
    ][metric];
  const values = [...a.samples, ...b.samples].map(val),
    lo = Math.min(...values),
    hi = Math.max(...values, lo + 0.01);
  const c = $("longChart"),
    w = c.clientWidth,
    h = c.clientHeight,
    r = devicePixelRatio;
  c.width = w * r;
  c.height = h * r;
  const ctx = c.getContext("2d");
  ctx.scale(r, r);
  const X = (x) => 40 + ((w - 55) * x) / duration,
    Y = (y) => h - 22 - ((h - 34) * (y - lo)) / (hi - lo);
  ctx.font = "11px monospace";
  ctx.fillStyle = "#60736f";
  for (let i = 0; i < 5; i++) {
    const v = lo + ((hi - lo) * i) / 4;
    ctx.fillText(fmt(v, 1), 0, Y(v) + 4);
    ctx.fillStyle = "#dce5e2";
    ctx.fillRect(40, Y(v), w - 55, 1);
    ctx.fillStyle = "#60736f";
    ctx.fillText(
      fmt((duration * i) / 14400, 1) + "h",
      X((duration * i) / 4) - 18,
      h - 5,
    );
  }
  for (const [s, color] of [
    [b, "#c77735"],
    [a, "#008276"],
  ]) {
    ctx.beginPath();
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.8;
    for (const x of s.samples) {
      if (x.t > duration) break;
      ctx.lineTo(X(x.t), Y(val(x)));
      if (metric === 1)
        ctx.lineTo(X(Math.min(duration, x.t + x.duration)), Y(val(x)));
    }
    ctx.stroke();
  }
  ctx.fillStyle = "#243e39";
  ctx.fillRect(X(t), 4, 1, h - 23);
  $("keyPower").innerHTML =
    '<b style="color:#008276">● ' +
    a.name +
    "</b> · " +
    fmt(a.meanW) +
    ' W mean &nbsp; <b style="color:#b0672c">● ' +
    b.name +
    "</b> · " +
    fmt(b.meanW) +
    " W mean · equal elapsed time";
  $("stamp").textContent = fmt(t / 3600) + " h";
  $("powerCards").innerHTML = [
    [
      a.kind === "sleep" ? "Standby" : "Cycle " + f.game + " · " + f.label,
      fmt(f.soc * 100, 1) + "%",
      fmt(f.remaining) + " Wh available",
    ],
    [
      f.mode + " · interval " + fmt(f.wh * 1000, 2) + " mWh",
      fmt(f.watts) + " W",
      fmt(f.used, 3) + " Wh net · " + fmt(f.voltage) + " V",
    ],
    [
      "At scenario mean",
      fmt(f.hoursLeft, 1) + " h",
      fmt(f.gamesLeft, 1) +
        " cycles · pack " +
        fmt(f.temperatures[3], 1) +
        " °C",
    ],
  ]
    .map(
      ([k, v, m]) =>
        "<section>" + k + "<strong>" + v + "</strong>" + m + "</section>",
    )
    .join("");
  $("budget").textContent =
    "Full scenario · " +
    fmt(a.computeWh) +
    " Wh compute · " +
    fmt(a.sensingWh) +
    " Wh sensing · " +
    fmt(a.copperWh) +
    " Wh copper · " +
    fmt(a.driverWh) +
    " Wh drive · " +
    fmt(a.converterWh) +
    " Wh conversion · " +
    fmt(a.peakW) +
    " W peak demand ";
  if (a.warning != null) {
    const warning = document.createElement("button");
    warning.className = "warn";
    warning.textContent = "↗ Surface ≥ 40 °C";
    warning.onclick = () => {
      stop();
      $("hours").value = a.warning;
      draw();
    };
    $("budget").append(warning);
  }
  if (a.fault) {
    const jump = document.createElement("button");
    jump.textContent = "↗ " + a.fault;
    jump.className = "warn";
    jump.onclick = () => {
      stop();
      $("hours").value = duration;
      draw();
    };
    $("budget").append(jump);
  }
}
new ResizeObserver(() => draw()).observe(lab);
