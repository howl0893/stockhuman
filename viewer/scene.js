import * as T from "three";
import { OrbitControls } from "./vendor/OrbitControls.js";
const $ = (id) => document.getElementById(id),
  V = (p, h = 0) => new T.Vector3(p[0] - 175, h, 175 - p[1]);
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(31, 1, 5, 5000);
const renderer = new T.WebGLRenderer({
  alpha: true,
  antialias: true,
  preserveDrawingBuffer: true,
});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFSoftShadowMap;
$("stage").append(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
controls.maxPolarAngle = 1.55;
controls.minDistance = 70;
controls.maxDistance = 2200;
const light = new T.DirectionalLight(0xfff6e8, 2.35);
light.position.set(-210, 480, 240);
light.castShadow = true;
Object.assign(light.shadow.camera, {
  left: -340,
  right: 340,
  top: 340,
  bottom: -340,
  near: 10,
  far: 1100,
});
light.shadow.mapSize.set(2048, 2048);
light.shadow.bias = -0.00028;
light.shadow.normalBias = 0.28;
light.shadow.radius = 4;
const rim = new T.DirectionalLight(0xe4f3ff, 1.5);
rim.position.set(200, 190, -270);
scene.add(new T.HemisphereLight(0xfffdfa, 0xe0c4ac, 1.65), light, rim);
const group = () => new T.Group();
function mat(color, options = {}) {
  return new T.MeshStandardMaterial({ color, roughness: 0.54, ...options });
}
function mesh(parent, g, m, x = 0, y = 0, z = 0) {
  const o = new T.Mesh(g, m);
  o.position.set(x, y, z);
  o.castShadow = o.receiveShadow = true;
  parent.add(o);
  return o;
}
const box = (p, m, w, h, d, y) => mesh(p, new T.BoxGeometry(w, h, d), m, 0, y);
function plane(p, m, size, y) {
  const o = mesh(p, new T.PlaneGeometry(size, size), m, 0, y);
  o.rotation.x = -Math.PI / 2;
  o.castShadow = false;
  return o;
}
const canvas = (w, h = w) =>
  Object.assign(document.createElement("canvas"), { width: w, height: h });
function texture(c) {
  const map = new T.CanvasTexture(c);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 8;
  return map;
}
let seed = 437;
const random = () => (seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296;
function grain(ctx, x, y, w, h, fill, strength = 1) {
  ctx.save();
  ctx.translate(x, y);
  ctx.fillStyle = fill;
  ctx.fillRect(0, 0, w, h);
  ctx.beginPath();
  ctx.rect(0, 0, w, h);
  ctx.clip();
  const phi = random() * 8;
  for (let j = -12; j < w + 12; j++) {
    ctx.beginPath();
    for (let k = 0; k <= h; k += 4)
      ctx.lineTo(
        j +
          Math.sin(k * 0.025 + phi + j * 0.025) * 2.5 +
          Math.sin(k * 0.009 + j * 0.06) * 4 +
          random() * 0.65,
        k,
      );
    ctx.strokeStyle = random() < 0.6 ? "#381907" : "#fff2c9";
    ctx.globalAlpha = random() * 0.16 * strength;
    ctx.lineWidth = 0.35 + random() * 1.4;
    ctx.stroke();
  }
  ctx.restore();
}
function boardTexture(choice) {
  seed = 437;
  const palettes = [
    ["#e8cda2", "#8f583c", "#57331f"],
    ["#e7dfcd", "#63706e", "#2e3839"],
    ["#f2ce91", "#a95638", "#6d3426"],
  ];
  let [cream, dark, edge] = palettes[choice];
  const c = canvas(2000),
    ctx = c.getContext("2d");
  grain(ctx, 0, 0, 2000, 2000, edge);
  // Four mitred wood rails. 4 pixels/mm, continuous 50 mm sliding border.
  for (let i = 0; i < 4; i++) {
    ctx.save();
    ctx.translate(1000, 1000);
    ctx.rotate((i * Math.PI) / 2);
    ctx.translate(-1000, -1000);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(2000, 0);
    ctx.lineTo(1800, 200);
    ctx.lineTo(200, 200);
    ctx.closePath();
    ctx.clip();
    ctx.translate(2000, 0);
    ctx.rotate(Math.PI / 2);
    grain(ctx, 0, 0, 205, 2000, edge, 0.85);
    ctx.restore();
  }
  ctx.lineWidth = 2;
  ctx.strokeStyle = "#dfb579";
  ctx.strokeRect(13, 13, 1974, 1974);
  ctx.strokeStyle = "#342218";
  ctx.lineWidth = 6;
  ctx.strokeRect(195, 195, 1610, 1610);
  for (let i = 0; i < 8; i++)
    for (let j = 0; j < 8; j++)
      grain(
        ctx,
        200 + i * 200,
        200 + j * 200,
        200,
        200,
        (i + j) % 2 ? dark : cream,
      );
  ctx.strokeStyle = "#e7c790";
  ctx.lineWidth = 3;
  ctx.strokeRect(192, 192, 1616, 1616);
  ctx.fillStyle = "#f6deb5";
  ctx.font = "bold 31px Georgia";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  for (let i = 0; i < 8; i++) {
    let p = 300 + i * 200;
    for (const b of [158, 1842]) {
      ctx.fillText("ABCDEFGH"[i], p, b);
      ctx.fillText(8 - i, b, p);
    }
  }
  return texture(c);
}
function wood(color) {
  const c = canvas(256, 512);
  grain(c.getContext("2d"), 0, 0, 256, 512, color, 0.68);
  return mat(0xffffff, { map: texture(c), roughness: 0.39 });
}
// The inlay and perimeter share the box's +Y face at y = 0. A second
// plane over a solid wood lid can depth-fight at normal camera distances.
function edgeMaterial() {
  const c = canvas(2000, 72);
  const ctx = c.getContext("2d");
  ctx.save();
  ctx.translate(2000, 0);
  ctx.rotate(Math.PI / 2);
  grain(ctx, 0, 0, 72, 2000, "#583522", 0.68);
  ctx.restore();
  ctx.fillStyle = "#bb925e";
  ctx.fillRect(0, 63, 2000, 3);
  return mat(0xffffff, { map: texture(c), roughness: 0.39 });
}
const board = group(),
  side = edgeMaterial(),
  surface = mat(0xffffff, { map: boardTexture(0) }),
  base = box(board, [side, side, surface, side, side, side], 500, 1, 500, 0),
  foot = box(board, mat(0x32261e), 448, 1, 448, -19);
scene.add(board);
const shadow = plane(
  scene,
  new T.ShadowMaterial({ opacity: 0.17 }),
  3000,
  -22.1,
);
const woods = [wood("#efcf98"), wood("#302420")];
const body = [
  [0.87, 0],
  [0.96, 0.018],
  [1, 0.045],
  [0.98, 0.075],
  [0.9, 0.091],
  [0.87, 0.108],
  [0.91, 0.121],
  [0.89, 0.145],
  [0.79, 0.17],
  [0.73, 0.21],
  [0.6, 0.25],
  [0.5, 0.29],
  [0.4, 0.36],
  [0.34, 0.46],
  [0.34, 0.51],
  [0.39, 0.55],
  [0.59, 0.56],
  [0.66, 0.58],
  [0.64, 0.605],
  [0.5, 0.62],
  [0.47, 0.64],
];
function piece(kind, props) {
  const [h, b] = props,
    r = b / 2,
    m = woods[kind === kind.toUpperCase() ? 0 : 1],
    k = kind.toUpperCase(),
    g = group();
  function lathe(pts) {
    return mesh(
      g,
      new T.LatheGeometry(
        pts.map(([x, y]) => new T.Vector2(x * r, y * h)),
        48,
      ),
      m,
    );
  }
  function ball(x, y, z, rad, ry) {
    let o = mesh(g, new T.SphereGeometry(rad, 28, 18), m, x, y, z);
    o.scale.y = ry / rad;
    return o;
  }
  const cap = {
    P: [
      [0.32, 0.67],
      [0, 0.68],
    ],
    R: [
      [0.5, 0.65],
      [0.56, 0.68],
      [0.72, 0.7],
      [0.78, 0.77],
      [0.78, 0.855],
      [0.68, 0.87],
      [0, 0.87],
    ],
    K: [
      [0.37, 0.69],
      [0.57, 0.78],
      [0.61, 0.82],
      [0.44, 0.84],
      [0, 0.84],
    ],
    Q: [
      [0.33, 0.68],
      [0.4, 0.73],
      [0.65, 0.84],
      [0.62, 0.87],
      [0.38, 0.89],
      [0, 0.89],
    ],
    B: [
      [0.37, 0.675],
      [0.51, 0.72],
      [0.55, 0.765],
      [0.52, 0.81],
      [0.39, 0.86],
      [0.12, 0.925],
      [0, 0.94],
    ],
  };
  if (k === "N") {
    lathe([...body.slice(0, 11), [0.76, 0.28], [0.69, 0.31], [0, 0.31]]);
    const s = new T.Shape();
    s.moveTo(-0.7, 0.29);
    s.bezierCurveTo(-0.8, 0.54, -0.82, 0.78, -0.18, 0.92);
    s.lineTo(0.03, 0.995);
    s.lineTo(0.14, 0.91);
    s.lineTo(0.39, 0.96);
    s.lineTo(0.4, 0.85);
    s.lineTo(0.91, 0.67);
    s.lineTo(0.8, 0.58);
    s.lineTo(0.55, 0.58);
    s.lineTo(0.13, 0.66);
    s.bezierCurveTo(-0.05, 0.51, 0.54, 0.49, 0.66, 0.29);
    s.closePath();
    const geo = new T.ExtrudeGeometry(s, {
      depth: 0.55,
      bevelThickness: 0.11,
      bevelSize: 0.023,
      bevelSegments: 4,
    });
    const horse = mesh(g, geo, m, 0, 0, -0.275 * r);
    horse.scale.set(r, h, r);
    for (let sign of [-1, 1])
      ball(0.28 * r, 0.793 * h, 0.38 * sign * r, r * 0.07, r * 0.07);
    g.rotation.y = kind === "N" ? 0.53 : Math.PI + 0.53;
  } else {
    lathe([...body, ...cap[k]]);
    if (k === "P") ball(0, 0.817 * h, 0, 0.56 * r, 0.183 * h);
    if (k === "B") ball(0, 0.954 * h, 0, 0.18 * r, 0.046 * h);
    if (k === "K") {
      box(g, m, r * 0.19, h * 0.17, r * 0.25, 0.915 * h);
      box(g, m, r * 0.65, h * 0.044, r * 0.25, 0.94 * h);
    }
    if (k === "Q") {
      ball(0, 0.937 * h, 0, 0.23 * r, 0.063 * h);
    }
    if (k === "R" || k === "Q")
      for (let i = 0; i < (k === "R" ? 6 : 9); i++) {
        const a = (i * 2 * Math.PI) / (k === "R" ? 6 : 9);
        if (k === "R") {
          const o = mesh(
            g,
            new T.BoxGeometry(0.43 * r, 0.15 * h, 0.27 * r),
            m,
            0.62 * r * Math.sin(a),
            0.925 * h,
            0.62 * r * Math.cos(a),
          );
          o.rotation.y = a;
        } else
          ball(
            0.62 * r * Math.sin(a),
            0.875 * h,
            0.62 * r * Math.cos(a),
            0.093 * r,
            0.093 * r,
          );
      }
  }
  return g;
}
function line(parent, pts, color, opacity = 1, always = true) {
  const g = new T.BufferGeometry().setFromPoints(pts);
  const l = new T.Line(
    g,
    new T.LineBasicMaterial({
      color,
      transparent: true,
      opacity,
      depthTest: !always,
      depthWrite: false,
    }),
  );
  l.renderOrder = 4;
  parent.add(l);
  return l;
}
function ring(p, r, color) {
  const o = planeRing(p, r, color);
  o.renderOrder = 5;
  return o;
}
function planeRing(p, r, color) {
  let o = mesh(
    p,
    new T.RingGeometry(r - 0.55, r + 0.55, 64),
    new T.MeshBasicMaterial({
      color,
      transparent: true,
      depthTest: false,
      depthWrite: false,
      side: T.DoubleSide,
    }),
  );
  o.rotation.x = -Math.PI / 2;
  o.castShadow = false;
  return o;
}
function dot(p, y, color, r = 2) {
  const o = mesh(
    p,
    new T.SphereGeometry(r, 16, 10),
    new T.MeshBasicMaterial({ color, depthTest: false, transparent: true }),
    0,
    y,
  );
  o.renderOrder = 8;
  o.castShadow = false;
  return o;
}
let data,
  actors = [],
  coils = [],
  dynamic,
  chosen,
  actual,
  expected,
  ghost,
  selection,
  forceGroup,
  zoom = 0,
  activeFrame,
  compare = null,
  dirty = true;
let heatCtx, heatPlane, fieldLut, stream;
const streamPaths = await (window.readLocal
  ? window.readLocal("runs/lines.json")
  : fetch("runs/lines.json").then((r) => r.json()));
(window.readLocal
  ? window.readLocal("runs/field.json")
  : fetch("runs/field.json").then((r) => r.json())
).then((v) => {
  fieldLut = v;
  dirty = true;
});
const heatCanvas = canvas(144);
heatCtx = heatCanvas.getContext("2d");
const heatMap = texture(heatCanvas);
heatPlane = plane(
  scene,
  new T.MeshBasicMaterial({
    map: heatMap,
    transparent: true,
    depthWrite: false,
  }),
  400,
  0.35,
);
heatPlane.visible = false;
function heat(frame) {
  const kernel = fieldLut?.[data.config.div];
  if (!kernel || data.config.gap !== 2.7) return;
  const n = 144,
    arr = new Float32Array(n * n);
  frame.amps.forEach((current, i) => {
    if (Math.abs(current) < 0.001) return;
    const [x, y] = data.sites[i],
      r = kernel[data.layers[i]],
      u = ((x + 25) * n) / 400,
      v = ((375 - y) * n) / 400;
    for (let j = Math.max(0, Math.floor(v - 36)); j < Math.min(n, v + 36); j++)
      for (
        let k = Math.max(0, Math.floor(u - 36));
        k < Math.min(n, u + 36);
        k++
      ) {
        const index = Math.round(
          (Math.hypot(k + 0.5 - u, j + 0.5 - v) * 800) / n,
        );
        if (index < r.length) arr[j * n + k] += current * r[index];
      }
  });
  const image = heatCtx.createImageData(n, n);
  arr.forEach((val, i) =>
    image.data.set(
      [
        ...(val > 0 ? [255, 93, 32] : [0, 160, 253]),
        Math.min(225, Math.abs(val) * 120),
      ],
      4 * i,
    ),
  );
  heatCtx.putImageData(image, 0, 0);
  heatMap.needsUpdate = true;
}
function clean() {
  if (!dynamic) return;
  dynamic.traverse((o) => {
    o.geometry?.dispose();
    if (o.material && !woods.includes(o.material)) o.material.dispose();
  });
  scene.remove(dynamic);
}
export function loadScene(run, auto = false) {
  clean();
  data = run;
  dynamic = group();
  scene.add(dynamic);

  activeFrame = null;
  stream = group();
  dynamic.add(stream);
  streamPaths[run.config.div].forEach((points) =>
    line(
      stream,
      points.map(([x, y]) => new T.Vector3(x, y, 0)),
      0x79d9ed,
      0.9,
    ),
  );
  actors = Array.from(run.pieces, (k, i) => {
    const p = piece(k, run.props[i]);
    dynamic.add(p);
    const markers = group();
    dynamic.add(markers);
    const com = dot(markers, run.props[i][3], 0xf8bd37, 2.6);
    const mag = dot(markers, 1.5, 0x008ef0, 3.5);
    const axis = new T.ArrowHelper(
      new T.Vector3(0, 1, 0),
      new T.Vector3(0, 1.5, 0),
      12,
      0x27a3ff,
      3,
      2,
    );
    markers.add(axis);
    const contact = ring(markers, run.props[i][1] * 0.4, 0x0fa895);
    const hit = ring(dynamic, run.props[i][1] / 2, 0xeb6645);
    const arrow = new T.ArrowHelper(
      new T.Vector3(0, 1, 0),
      new T.Vector3(),
      10,
      0xf05329,
      4,
      2,
    );
    dynamic.add(arrow);
    for (const a of [axis, arrow])
      a.traverse((o) => {
        if (o.material) {
          o.material.depthTest = false;
          o.material.transparent = true;
          o.renderOrder = 7;
        }
      });
    return { p, markers, contact, hit, arrow };
  });
  const N = 7 * run.config.div;
  const active = new Map(
    run.sites.map(([x, y], i) => [
      Math.round((x * N) / 350) + "," + Math.round((y * N) / 350),
      i,
    ]),
  );
  const faint = group();
  dynamic.add(faint);
  const loops = run.windings.map((path) =>
    new T.BufferGeometry().setFromPoints(
      path.map(([x, y]) => new T.Vector3(x, 0, -y)),
    ),
  );
  coils = run.sites.map(([x, y], i) => {
    const g = group();
    dynamic.add(g);
    g.position.copy(V([x, y], 1.5 - run.config.gap - run.layers[i] * 0.45));
    const lines = loops.map((geo, j) => {
      let o = new T.Line(
        geo,
        new T.LineBasicMaterial({ transparent: true, depthWrite: false }),
      );
      g.add(o);
      o.position.y = -0.2 * j;
      return o;
    });
    return { g, lines };
  });
  // Outlines show unused sites without drawing a million redundant turns.
  const ext = run.config.ring ? run.config.div : 0;
  for (let i = -ext; i <= N + ext; i++)
    for (let j = -ext; j <= N + ext; j++) {
      if (
        run.config.ring === "castle" &&
        (j < 0 || j > N) &&
        ((i * 350) / N < 225 || (i * 350) / N > 375)
      )
        continue;
      if (run.config.ring === "sides" && (j < 0 || j > N)) continue;
      const pair = run.config.compact_winding
        ? Math.abs((i + j) % 2)
        : 2 * Math.abs(i % 2) + Math.abs(j % 2);
      if (active.has(i + "," + j)) continue;
      let pos = V(
        [(i * 350) / N, (j * 350) / N],
        1.5 - run.config.gap - 0.45 * pair,
      );
      let r = run.config.compact_winding
        ? 350 / N / Math.sqrt(2) - 0.4
        : 350 / N - 1.2;
      const circle = line(
        faint,
        Array.from({ length: 33 }, (_, k) =>
          pos
            .clone()
            .add(
              new T.Vector3(
                r * Math.cos((k * Math.PI) / 16),
                0,
                r * Math.sin((k * Math.PI) / 16),
              ),
            ),
        ),
        0xba8e62,
        0.32,
        false,
      );
      circle.userData.layer = pair;
    }
  dynamic.userData.faint = faint;
  chosen = ring(dynamic, 18, 0x009983);
  actual = line(
    dynamic,
    run.frames.map((f) => V(f.x[0], 1)),
    0x00ad90,
  );
  expected = line(dynamic, [V(run.start, 1), V(run.goal, 1)], 0x253c43);
  ghost = ring(dynamic, 15, 0xef843e);
  selection = 0;
  if (!auto || $("camera").value === "Detail") setCamera();
}
export function select(i) {
  selection = i;
  dirty = true;
}
export function setCamera() {
  if (!data) return;
  const mode = $("camera").value;
  const w = $("stage").clientWidth,
    h = $("stage").clientHeight;
  const focus =
    selection < actors.length
      ? activeFrame?.x[selection] || data.frames[0].x[selection]
      : data.sites[selection - actors.length];
  const target =
    mode === "Detail"
      ? V(focus, 14)
      : mode === "Follow"
        ? V(activeFrame?.x[0] || data.start, 14)
        : new T.Vector3(0, 5, 0);
  const directions = {
    Perspective: [0.34, 0.95, 1.25],
    Overhead: [0, 1, 0.0001],
    "Low angle": [0.48, 0.4, 1.3],
    Detail: [0.42, 0.7, 1.15],
    Follow: [0, 0.85, 1.15],
  };
  const dist =
    (mode === "Detail"
      ? 320
      : mode === "Follow"
        ? 455
        : mode === "Overhead"
          ? 910
          : mode === "Low angle"
            ? 835
            : 955) *
    (!["Detail", "Follow"].includes(mode) ? 1.2 : 1) *
    Math.max(1, (1.24 * h) / w);
  controls.target.copy(target);
  camera.position
    .copy(target)
    .addScaledVector(new T.Vector3(...directions[mode]).normalize(), dist);
  controls.update();
  dirty = true;
}
export function material() {
  surface.map.dispose();
  surface.map = boardTexture($("wood").selectedIndex);
  woods.forEach(
    (m) => (m.roughness = [0.39, 0.85, 0.2][$("finish").selectedIndex]),
  );
  dirty = true;
}
controls.addEventListener("change", () => (dirty = true));
new ResizeObserver(() => {
  const w = $("stage").clientWidth,
    h = $("stage").clientHeight;
  if (!w || !h) return;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h, false);
  setCamera();
}).observe($("stage"));
let down;
renderer.domElement.addEventListener(
  "pointerdown",
  (e) => (down = [e.clientX, e.clientY]),
);
renderer.domElement.addEventListener("pointerup", (e) => {
  if (!down || Math.hypot(down[0] - e.clientX, down[1] - e.clientY) > 4) return;
  const rect = renderer.domElement.getBoundingClientRect(),
    ray = new T.Raycaster();
  ray.params.Line.threshold = 0.65;
  ray.setFromCamera(
    new T.Vector2(
      (2 * (e.clientX - rect.left)) / rect.width - 1,
      1 - (2 * (e.clientY - rect.top)) / rect.height,
    ),
    camera,
  );
  const roots = [...actors.map((a) => a.p), ...coils.map((a) => a.g)];
  const hit = ray
    .intersectObjects(
      roots.filter((o) => o.visible),
      true,
    )
    .find((h) => h.object.visible);
  if (hit) {
    let root = hit.object;
    while (root.parent !== dynamic) root = root.parent;
    $("object").selectedIndex = roots.indexOf(root);
    $("object").dispatchEvent(new Event("change"));
  }
});
export function draw(f, other, refresh = false) {
  if (!data || (!dirty && !refresh && activeFrame === f && compare === other))
    return;
  compare = other;
  const inspect = document.body.dataset.mode !== "Experience";
  const see = (id) => inspect && $(id).checked;
  const layer = +$("layer").value,
    xray = see("xray"),
    magnify = inspect ? +$("scale").value : 1;
  if ($("camera").value === "Follow") {
    const next = V(f.x[0], 14);
    camera.position.add(next.clone().sub(controls.target));
    controls.target.copy(next);
    controls.update();
  }
  const ghosted = see("ghost");
  for (const m of woods) {
    if (m.transparent !== ghosted) {
      m.transparent = ghosted;
      m.needsUpdate = true;
    }
    m.opacity = ghosted ? 0.28 : 1;
    m.depthWrite = !ghosted;
  }
  actors.forEach(({ p, markers, contact, hit, arrow }, i) => {
    const center = V(f.x[i]);
    if (i && magnify > 1) center.lerp(V(data.frames[0].x[i]), 1 - magnify);
    p.position.copy(center);
    markers.visible = see("parts");
    markers.position.copy(center);
    contact.material.color.set(f.util[i] > 0.8 ? 0xe34a1c : 0x00cbb0);
    hit.visible = see("bounds");
    hit.position.copy(center);
    arrow.visible = see("vectors");
    if (arrow.visible) {
      const [x, y, z] = f.f[i],
        vec = new T.Vector3(x, z, -y);
      arrow.visible = vec.length() > 0.05;
      arrow.position.copy(center).y = 2;
      arrow.setLength(
        vec.length() * 0.85,
        Math.min(5, vec.length() * 0.22),
        Math.min(3, vec.length() * 0.14),
      );
      arrow.setDirection(vec.normalize());
    }
  });
  const height = +$("thickness").value,
    edge = Math.min(18, height - 2);
  base.scale.y = edge;
  base.position.y = -edge / 2;
  foot.scale.y = height - edge;
  foot.position.y = -(height + edge) / 2;
  shadow.position.y = -height - 0.1;
  side.visible = foot.visible = base.castShadow = !xray;
  if (surface.transparent !== xray) {
    surface.transparent = xray;
    surface.needsUpdate = true;
  }
  surface.opacity = xray ? 0.17 : 1;
  surface.depthWrite = !xray;
  scene.background = xray ? new T.Color(0x182829) : null;
  dynamic.userData.faint.visible = xray;
  dynamic.userData.faint.children.forEach(
    (o) =>
      (o.visible = layer < 0 || o.userData.layer === Math.floor(layer / 2)),
  );
  coils.forEach(({ g, lines }, i) => {
    const amps = f.amps[i];
    g.visible = xray;
    lines.forEach((l, j) => {
      l.visible = layer < 0 || layer === data.layers[i] * 2 + j;
      l.material.color.set(
        Math.abs(amps) < 0.008 ? 0xdd9554 : amps > 0 ? 0xff7437 : 0x37ceff,
      );
      l.material.opacity =
        Math.abs(amps) < 0.008
          ? 0.065
          : 0.42 + Math.min(0.58, Math.abs(amps) * 0.6);
    });
  });
  stream.visible = see("lines");
  if (stream.visible) {
    const id =
      selection >= actors.length
        ? selection - actors.length
        : f.amps.reduce(
            (best, v, i) => (Math.abs(v) > Math.abs(f.amps[best]) ? i : best),
            0,
          );
    stream.position.copy(coils[id].g.position);
    stream.children.forEach((l) =>
      l.material.color.set(
        Math.abs(f.amps[id]) < 0.001
          ? 0x889090
          : f.amps[id] > 0
            ? 0xff7437
            : 0x00baff,
      ),
    );
  }
  heatPlane.visible = see("heat") && data.config.gap === 2.7;
  if (heatPlane.visible) heat(f);
  chosen.visible = inspect;
  chosen.position.copy(
    selection < actors.length
      ? actors[selection].p.position
      : coils[selection - actors.length].g.position,
  );
  chosen.position.y = 1;
  chosen.scale.setScalar(
    selection < actors.length
      ? (data.props[selection][1] + 4) / 36
      : (350 / (7 * data.config.div) - 1) / 18,
  );
  expected.visible = actual.visible = see("paths");
  expected.material.color.set(xray ? 0xffffff : 0x234239);
  actual.geometry.setDrawRange(0, data.frames.indexOf(f) + 1);
  ghost.visible = !!other && inspect;
  if (other) ghost.position.copy(V(other.x[0], 1));
  activeFrame = f;
  renderer.render(scene, camera);
  dirty = false;
}
