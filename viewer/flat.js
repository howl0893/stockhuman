// Accessible fallback when the browser cannot initialize WebGL 2.
const $ = (id) => document.getElementById(id);
const c = document.createElement("canvas"),
  g = c.getContext("2d");
$("stage").replaceChildren(c);
$("camera").replaceChildren(new Option("2D · WebGL unavailable"));
for (const id of [
  "camera",
  "focus",
  "home",
  "wood",
  "finish",
  "heat",
  "lines",
  "ghost",
  "parts",
  "vectors",
  "layer",
  "xray",
  "bounds",
])
  $(id).disabled = true;
let r,
  s = 0,
  last = null,
  comparison;
export function loadScene(run) {
  r = run;
  s = 0;
  last = null;
}
export function select(i) {
  s = i;
}
export function setCamera() {}
export function material() {}
new ResizeObserver(() => (last = null)).observe(c);
export function draw(f, other, refresh) {
  if (last === f && comparison === other && !refresh) return;
  last = f;
  comparison = other;
  c.width = c.clientWidth * devicePixelRatio;
  c.height = c.clientHeight * devicePixelRatio;
  const k = Math.min(c.width, c.height) / 620;
  g.translate(c.width / 2, c.height / 2 + 10 * k);
  g.scale(k, k);
  g.fillStyle = "#4e342a";
  g.fillRect(-250, -250, 500, 500);
  g.fillRect(-213, -213, 426, 426);
  for (let i = 0; i < 8; i++)
    for (let j = 0; j < 8; j++) {
      g.fillStyle = (i + j) % 2 ? "#946747" : "#ebd4af";
      g.fillRect(i * 50 - 200, j * 50 - 200, 50, 50);
    }
  const point = (p) => [p[0] - 175, 175 - p[1]];
  if ($("paths").checked && document.body.dataset.mode !== "Experience") {
    g.beginPath();
    for (let p of r.frames) {
      g.lineTo(...point(p.x[0]));
      if (p === f) break;
    }
    g.strokeStyle = "#007967";
    g.lineWidth = 2;
    g.stroke();
  }
  g.textAlign = "center";
  g.textBaseline = "middle";
  f.x.forEach((p, i) => {
    const piece = r.pieces[i],
      white = piece === piece.toUpperCase();
    const pos = point(p),
      scale =
        i && document.body.dataset.mode !== "Experience"
          ? +$("scale").value
          : 1;
    if (scale > 1)
      for (let j = 0; j < 2; j++)
        pos[j] += (scale - 1) * (pos[j] - point(r.frames[0].x[i])[j]);
    g.beginPath();
    g.arc(...pos, r.props[i][1] / 2, 0, 7);
    g.fillStyle = white ? "#fff4d5" : "#362920";
    g.fill();
    g.lineWidth = 2;
    g.strokeStyle = i === s ? "#008977" : "#4c3726";
    g.stroke();
    g.font = "bold 17px Georgia";
    g.fillStyle = white ? "#402c20" : "#fff";
    g.fillText(piece.toUpperCase(), ...pos);
  });
  if (other) {
    g.beginPath();
    g.arc(...point(other.x[0]), 17, 0, 7);
    g.strokeStyle = "#ff9933";
    g.stroke();
  }
}
