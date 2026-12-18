/* Film times in seconds, distances in metres on the local map and km at the pole.
   All geometry and the story outline are local files. See survey.py for provenance. */
"use strict";
const { rail, relief, coast, chapters, visits } = SURVEY;
const $ = (id) => document.getElementById(id);
const clamp = (x, low, high) => Math.max(low, Math.min(high, x));
const lerp = (a, b, f) => a + (b - a) * f;
const TAU = 2 * Math.PI;
const deg = Math.PI / 180;
const clock = (t) =>
  [Math.floor(t / 3600), Math.floor(t / 60) % 60, Math.floor(t) % 60]
    .map((x) => String(x).padStart(2, "0"))
    .join(":");
const duration = 10800;
const harbor = chapters[3][0],
  arrival = chapters[7][0];
const chapterLabels = [
  "Mo i Rana",
  "Saltfjellet",
  "Fjords",
  "Bodø",
  "Lofoten",
  "Svalbard",
  "Lanterns",
  "Arrival",
];
const visitTitles = [
  "The stolen pom-pom",
  "A snowy replacement",
  "The silver curve",
  "A borrowed yawn",
  "Both mittens",
];
const scene = [3390, 3435, 3480];
const reviewEnd = scene[0] + 600;
// A film may include quiet travel on either side of a visit. Keep its
// playback clock independent of the times Pip is on the glass.
const films = [
  [0, 90, "#opening-film", "B33"],
  [scene[0], reviewEnd, ".watch", "B27"],
  [visits[2][0], visits[2][1], "#bodo-film", "B29"],
];
// Times in the ten-minute film. The map always shows the surveyed railway.
const windowScenes = [
  [
    112,
    121,
    "A sleigh team is painted along the tunnel boards. Watch the parcels pass first. The reindeer follow on a gold trace.",
  ],
  [
    214,
    230,
    "Our own locomotive rounds a timber trestle and slips under the mountain. Watch for the same roofed shelters when our carriage reaches the bridge.",
  ],
  [
    230,
    260,
    "Look back at the red barn as we turn right. Our carriage passes under the two wooden snow shelters we saw across the valley.",
  ],
  [
    260,
    273,
    "The track eases left. Ahead, the lanterns on the tunnel mouth mark the same spot where our engine disappeared.",
  ],
  [
    273,
    280,
    "Under the hill, a painted winter rose passes our window. The engine reached this portal about 47 seconds before us.",
  ],
  [
    280,
    291,
    "The trees open up. We finish the turn back to the left and face along the mapped railway again.",
  ],
  [
    304,
    346,
    "The glass reflects the opposite seats. Watch the seven paper stars lift from their strings, then look for the same pattern beyond the stone arches.",
  ],
  [
    398,
    405,
    "A humpback and her calf swim under a painted night sky. Look for the lighthouse on the tunnel wall and again on the shore.",
  ],
  [
    424,
    438,
    "The green engine comes into view across the water. It passes over the stone arches on its way to a short tunnel.",
  ],
  [
    438,
    467,
    "Our carriage follows the same bend. Watch for the far side of the lighthouse island as the low green rail crosses the sill.",
  ],
  [
    467,
    479,
    "We steer left. The moon drifts across the glass as our carriage approaches the far end of the viaduct.",
  ],
  [
    479,
    484,
    "Our window reaches the green portal about 45 seconds after the engine. The track continues turning left under the hill.",
  ],
  [
    485,
    495,
    "Look just above the snowy bank between two small berry bushes. A curled fox lifts its head as our window draws level.",
  ],
];
const gold = "#f5c485",
  cream = "#fff2dc",
  mint = "#a2dfdb",
  deep = "#081924";

// Editorial anchors complement the chapter table. The little stretch of
// daylight between Krykja and Straumnakken gets a full 90 seconds on screen.
const railClock = [
  [0, rail.start],
  [14, rail.start],
  [295, 512.65],
  [615, 534.63],
  [825, 543.05],
  [1230, 571.09],
  [chapters[1][0], 579.05],
  [1560, rail.peak],
  [1890, 602.15],
  [2580, 633.88],
  [chapters[2][0], 647.76],
  [3080, 654.833],
  [3300, 665.4],
  [scene[0], 669.796],
  [scene[1], 669.98],
  [scene[2], 670.164],
  [3540, 674.23],
  [3765, 685.5],
  [reviewEnd, 704],
  [4080, 709.912],
  [4230, 720.65],
  [harbor, rail.end],
];
// After departure this is an imagined course in longitude and latitude.
// The line steers past western Spitsbergen, then north over sea ice.
const seaClock = [
  [harbor, ...rail.bodo],
  [4510, ...rail.bodo],
  [4750, 14.12, 67.43],
  [chapters[4][0], 13.08, 67.93],
  [5570, 12.67, 68.67],
  [6080, 12.95, 72.08],
  [6650, 12.8, 75.36],
  [chapters[5][0], 13.25, 77.3],
  [7400, 11.28, 78.26],
  [7980, 9.9, 80.05],
  [chapters[6][0], 9.14, 83.04],
  [9490, 11.38, 86.18],
  [arrival, 15, 90],
  [duration, 15, 90],
];
function interpolate(list, value, column = 0) {
  let i = list.findIndex((row) => row[column] >= value);
  if (i < 0) return list.at(-1);
  if (i === 0) return list[0];
  const a = list[i - 1],
    b = list[i],
    f = (value - a[column]) / (b[column] - a[column]);
  return a.map((x, j) => lerp(x, b[j], f));
}
function position(k) {
  k = clamp(k, rail.start, rail.end);
  const i = clamp(Math.floor((k - rail.start) / rail.step), 0, rail.points.length - 2);
  const begin = rail.start + rail.step * i;
  const f = clamp((k - begin) / Math.min(rail.step, rail.end - begin), 0, 1);
  return rail.points[i].map((value, j) => {
    const next = rail.points[i + 1][j];
    if (value === null || next === null) return value ?? next;
    return lerp(value, next, f);
  });
}
let side = 1;
function eyeAt(k) {
  const [x, y, h] = position(k),
    a = position(k - 0.1),
    b = position(k + 0.1);
  const bearing = (Math.atan2(b[0] - a[0], b[1] - a[1]) + side * rail.angle + TAU) % TAU;
  const covered = rail.covered.some(([lo, hi]) => k >= lo && k <= hi);
  const raised = rail.raised.some(([lo, hi]) => k >= lo && k <= hi);
  return { x, y, h, bearing, covered, raised };
}
function polar(lon, lat) {
  const d = (90 - lat) * 111.195,
    a = (lon - 15) * deg;
  return [Math.sin(a) * d, Math.cos(a) * d];
}
function fitCanvas(id) {
  const c = $(id),
    box = c.getBoundingClientRect();
  const w = box.width,
    h = box.height,
    dpr = clamp(window.devicePixelRatio || 1, 1, 2);
  if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
    c.width = Math.round(w * dpr);
    c.height = Math.round(h * dpr);
  }
  const g = c.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  g.lineCap = "round";
  g.lineJoin = "round";
  return { g, w, h };
}
function line(g, points, color, width = 1, dashes = []) {
  g.strokeStyle = color;
  g.lineWidth = width;
  g.setLineDash(dashes);
  g.beginPath();
  for (const [x, y] of points) g.lineTo(x, y);
  g.stroke();
  g.setLineDash([]);
}
function circle(g, x, y, r, fill, stroke = null, border = 1) {
  g.beginPath();
  g.arc(x, y, r, 0, TAU);
  g.fillStyle = fill;
  g.fill();
  if (stroke) {
    g.strokeStyle = stroke;
    g.lineWidth = border;
    g.stroke();
  }
}
function label(g, text, x, y, align = "center", color = cream, font = "13px Arial", shadow = true) {
  g.save();
  g.fillStyle = color;
  g.font = font;
  g.textAlign = align;
  g.textBaseline = "middle";
  if (shadow) {
    g.lineWidth = 3.5;
    g.strokeStyle = "#071925d1";
    g.strokeText(text, x, y);
  }
  g.fillText(text, x, y);
  g.restore();
}
function tint(g, x, y, r, rgba) {
  const l = g.createRadialGradient(x, y, 0, x, y, r);
  l.addColorStop(0, rgba);
  l.addColorStop(1, "transparent");
  g.fillStyle = l;
  g.fillRect(x - r, y - r, 2 * r, 2 * r);
}
function pin(g, x, y) {
  tint(g, x, y, 25, "#ffd07e99");
  circle(g, x, y, 9, "#163440aa", gold, 1.4);
  circle(g, x, y, 5.5, "#fff9df", "#94653b", 1.4);
}
const DEM = Uint8Array.from(atob(relief.cells), (v) => v.charCodeAt(0));
function ground(x, y) {
  const u = (x - relief.west) / relief.step,
    v = (relief.north - y) / relief.step;
  const a = Math.floor(u),
    b = Math.floor(v),
    i = b * relief.w + a;
  if (a < 0 || b < 0 || a >= relief.w - 1 || b >= relief.h - 1) return NaN;
  const tl = DEM[i],
    tr = DEM[i + 1],
    bl = DEM[i + relief.w],
    br = DEM[i + relief.w + 1];
  if (Math.max(tl, tr, bl, br) === 255) return NaN;
  return relief.unit * lerp(lerp(tl, tr, u - a), lerp(bl, br, u - a), v - b);
}
// Hillshade is computed once. Unknown cells outside the survey fade into the margin.
function terrainMap() {
  const c = document.createElement("canvas");
  c.width = relief.w;
  c.height = relief.h;
  const g = c.getContext("2d"),
    pix = g.createImageData(c.width, c.height);
  for (let i = 0; i < DEM.length; i++) {
    const z = DEM[i],
      k = i * 4;
    if (z === 255) continue;
    const val = (j) => (DEM[j] < 255 ? DEM[j] : z);
    const grad = (val(i + 1) - val(i - 1)) * 0.045 + (val(i + c.width) - val(i - c.width)) * 0.033;
    const shade = Math.tanh(grad) * 0.85;
    const q = Math.pow(z / 210, 1.35);
    const a = 1 + 0.47 * shade;
    const color = z < 1 ? [14, 38, 54] : [(35 + 75 * q) * a, (71 + 73 * q) * a, (77 + 81 * q) * a];
    for (let j = 0; j < 3; j++) pix.data[k + j] = color[j];
    pix.data[k + 3] = 255;
  }
  // Fade out the surveyed region near the eastern data boundary. Hatched
  // cells are outside the Norwegian grid and must not read as another fjord.
  for (let j = 0; j < c.height; j++) {
    let distance = 0;
    for (let i = c.width - 1; i >= 0; i--) {
      const k = (j * c.width + i) * 4;
      distance = pix.data[k + 3] === 0 ? 0 : Math.min(35, distance + 1);
      pix.data[k + 3] = 255 * Math.pow(distance / 35, 0.74);
    }
  }
  g.putImageData(pix, 0, 0);
  return c;
}
const terrain = terrainMap();
let targets = [],
  pathTargets = [];
function station(g, w, pt, name, time, offset, strong = false, selected = false) {
  const [x, y] = pt,
    [dx, dy] = offset;
  const font = strong ? "600 15px Georgia,serif" : "13px Arial";
  g.font = font;
  const span = g.measureText(name).width;
  const start = clamp(x + dx - (dx < 0 ? span : 0), 9, w - span - 9);
  const end = dx < 0 ? start + span + 4 : start - 4;
  if (Math.abs(dy) > 7 || Math.abs(dx) > 16)
    line(
      g,
      [
        [x, y],
        [end, y + dy],
      ],
      "#dbc8aa99",
      1,
    );
  if (!selected) circle(g, x, y, strong ? 4.2 : 3.1, deep, cream, 1.3);
  label(g, name, start, y + dy, "left", selected ? gold : cream, font);
  targets.push({ x: start - 6, y: y + dy - 10, w: span + 12, h: 21, t: time });
}
function localMap(g, w, h, eye) {
  const { x, y, bearing, covered } = eye;
  const scale = Math.min((w - 96) / 69300, (h - 119) / 115000);
  const tx = w * 0.5 - 491300 * scale,
    ty = (h + 13) / 2 + 7410800 * scale;
  const project = (a, b) => [tx + a * scale, ty - b * scale];
  g.fillStyle = "#233a42";
  g.fillRect(0, 0, w, h);
  for (let j = -h; j < w; j += 7)
    line(
      g,
      [
        [j, 0],
        [j + h, h],
      ],
      "#cde0d90f",
      1,
    );
  const [x0, y0] = project(relief.west - relief.step / 2, relief.north + relief.step / 2);
  g.drawImage(
    terrain,
    x0,
    y0,
    terrain.width * scale * relief.step,
    terrain.height * scale * relief.step,
  );
  g.fillStyle = "#0618262e";
  g.fillRect(0, 0, w, h);
  for (let i = 400000; i <= 600000; i += 20000) {
    const xx = project(i, 0)[0];
    line(
      g,
      [
        [xx, 0],
        [xx, h],
      ],
      "#c5e0dc14",
      0.75,
    );
  }
  for (let i = 7300000; i <= 7500000; i += 20000) {
    const yy = project(0, i)[1];
    line(
      g,
      [
        [0, yy],
        [w, yy],
      ],
      "#c5e0dc14",
      0.75,
    );
  }
  const route = rail.points.map(([a, b]) => project(a, b));
  line(g, route, "#09161bce", 5.4);
  line(g, route, gold, 2.3);
  for (let i = 0; i < route.length; i += 3)
    pathTargets.push([...route[i], Math.min(rail.start + i * rail.step, rail.end)]);
  const [px, py] = project(x, y);
  if (!covered) {
    const theta = bearing - Math.PI / 2,
      half = Math.atan(0.5 / 0.801),
      r = scale * 25000;
    const fan = g.createRadialGradient(px, py, 2, px, py, r);
    fan.addColorStop(0, "#ffda8d9c");
    fan.addColorStop(1, "#ffdf9910");
    g.fillStyle = fan;
    g.strokeStyle = "#ffcf8994";
    g.lineWidth = 1;
    g.beginPath();
    g.moveTo(px, py);
    g.arc(px, py, r, theta - half, theta + half);
    g.closePath();
    g.fill();
    g.stroke();
    line(
      g,
      [
        [px, py],
        [px + r * Math.cos(theta), py + r * Math.sin(theta)],
      ],
      "#ffe9b0c7",
      1,
      [3, 4],
    );
  }
  const edge = g.createLinearGradient(w * 0.76, 0, w, 0);
  edge.addColorStop(0, "#071a2300");
  edge.addColorStop(1, "#071a234d");
  g.fillStyle = edge;
  g.fillRect(0, 0, w, h);
  const size = 20000 * scale;
  line(
    g,
    [
      [18, h - 54],
      [18, h - 50],
      [18 + size, h - 50],
      [18 + size, h - 54],
    ],
    cream,
    1.2,
  );
  label(g, "20 km", 18 + size * 0.5, h - 62, "center", cream, "11px Arial");
  const cx = 31,
    cy = 86;
  label(g, "N", cx, cy - 15, "center", cream, "13px Georgia");
  g.beginPath();
  g.moveTo(cx, cy - 4);
  g.lineTo(cx - 6, cy + 16);
  g.lineTo(cx, cy + 11);
  g.lineTo(cx + 6, cy + 16);
  g.closePath();
  g.fillStyle = cream;
  g.fill();
  const places = [
    [rail.start, "Mo i Rana", 0, [12, 1], true],
    [543.05, "Dunderland", 825, [15, 10]],
    [579.05, "Arctic Circle", 1440, [-17, -4], true],
    [602.15, "Lønsdal", 1890, [15, 1]],
    [633.88, "Røkland", 2580, [-13, 3]],
    [647.76, "Rognan", 2940, [-18, -1]],
    [669.98, "Nervatnet", scene[1], [19, 13]],
    [674.23, "Fauske", 3540, [18, -19]],
    [685.5, "Valnesfjord", 3765, [-13, 18]],
    [rail.end, "Bodø", harbor, [-12, -8], true],
  ];
  for (const [k, name, t, shift, bold] of places) {
    const pt = project(...position(k));
    station(g, w, pt, name, t, shift, bold, Math.hypot(px - pt[0], py - pt[1]) < 7);
  }
  pin(g, px, py);
  $("mapkey").textContent = "Nordland Railway";
  $("mapscale").textContent = "Bane NOR · Kartverket";
}
function polarMap(g, w, h, k, t) {
  const scale = (h - 135) / 2640,
    xx = w * 0.55,
    yy = 62;
  const view = ([a, b]) => [xx + a * scale, yy + b * scale];
  const ocean = g.createLinearGradient(0, 0, 0, h);
  ocean.addColorStop(0, "#192d43");
  ocean.addColorStop(1, "#0e2c38");
  g.fillStyle = ocean;
  g.fillRect(0, 0, w, h);
  for (let delta = -60; delta <= 60; delta += 15) {
    const a = delta * deg;
    line(
      g,
      [
        [xx, yy],
        [xx + h * Math.sin(a) * 1.6, yy + h * Math.cos(a) * 1.6],
      ],
      "#61919748",
      1,
    );
  }
  for (let l = 65; l < 90; l += 5) {
    const r = (90 - l) * 111.195 * scale;
    circle(g, xx, yy, r, "transparent", "#6296a44f");
    if (l > 65)
      label(
        g,
        l + "° N",
        xx - r * 0.466,
        yy + r * 0.885 - 7,
        "right",
        "#96b9c5",
        "11px Arial",
        false,
      );
  }
  for (const ring of coast) {
    g.beginPath();
    for (const p of ring) g.lineTo(...view(p));
    g.closePath();
    g.fillStyle = "#426567";
    g.fill();
    g.strokeStyle = "#68908e";
    g.lineWidth = 0.85;
    g.stroke();
  }
  const route = rail.overview.map(([, lon, lat]) => view(polar(lon, lat)));
  line(g, route, deep, 4);
  line(g, route, gold, 2);
  const magic = seaClock.map(([, lon, lat]) => view(polar(lon, lat)));
  line(g, magic, deep, 4);
  line(g, magic, gold, 2.2, [5, 5]);
  for (let j = 0; j < seaClock.length - 1; j++) {
    for (let i = 0; i < 40; i++)
      pathTargets.push([
        lerp(magic[j][0], magic[j + 1][0], i / 40),
        lerp(magic[j][1], magic[j + 1][1], i / 40),
        lerp(seaClock[j][0], seaClock[j + 1][0], i / 40),
      ]);
  }
  const [, lon, lat] = t <= harbor ? interpolate(rail.overview, k) : interpolate(seaClock, t);
  const [px, py] = view(polar(lon, lat));
  const points = [
    [route[0], "Mo i Rana", 0, [23, 18]],
    [route.at(-1), "Bodø", harbor, [24, -7]],
    [magic[3], "Lofoten", chapters[4][0], [-18, -6]],
    [magic[7], "Svalbard", chapters[5][0], [27, -10]],
    [magic[10], "The lanterns", chapters[6][0], [20, -1]],
    [[xx, yy], "North Pole", arrival, [20, 1]],
  ];
  for (const [pt, name, time, offset] of points)
    station(g, w, pt, name, time, offset, true, Math.hypot(px - pt[0], py - pt[1]) < 5);
  pin(g, px, py);
  $("mapkey").textContent = "Imagined crossing";
  $("mapscale").textContent = "Natural Earth";
}

const compass = [
  "N",
  "NNE",
  "NE",
  "ENE",
  "E",
  "ESE",
  "SE",
  "SSE",
  "S",
  "SSW",
  "SW",
  "WSW",
  "W",
  "WNW",
  "NW",
  "NNW",
];
function sky(g, w, h, polarNight) {
  const paint = g.createLinearGradient(0, 0, 0, h);
  paint.addColorStop(0, "#152740");
  paint.addColorStop(0.48, polarNight ? "#25606c" : "#496382");
  paint.addColorStop(0.86, polarNight ? "#779ca1" : "#ecb98f");
  paint.addColorStop(1, "#39596a");
  g.fillStyle = paint;
  g.fillRect(0, 0, w, h);
  const rand = (i) => Math.abs(Math.sin(34.23 * i) * 3221.84) % 1;
  for (let i = 1; i < 108; i++) {
    circle(g, w * rand(i), h * rand(i + 331) * 0.57, rand(i + 271) * 0.97, "#f1f5e9aa");
  }
  const mx = w * 0.235,
    my = h * 0.254;
  tint(g, mx, my, 48, "#fcdbb641");
  circle(g, mx, my, Math.min(11, h * 0.069), "#ffeac7");
}
function silhouette(g, w, h, ys, base, edge, depth = 1) {
  g.beginPath();
  g.moveTo(0, h);
  ys.forEach((y, i) => g.lineTo((i / (ys.length - 1)) * w, y));
  g.lineTo(w, h);
  g.closePath();
  const grad = g.createLinearGradient(0, h * 0.2, 0, h);
  grad.addColorStop(0, base);
  grad.addColorStop(1, "#132c40");
  g.fillStyle = grad;
  g.fill();
  g.strokeStyle = edge;
  g.lineWidth = depth;
  g.stroke();
}
// Look along the same family of rays as the miniature. Each band contributes
// its highest apparent slope. No imaginary heights are filled into survey gaps.
function windowView(eye, t) {
  const { g, w, h } = fitCanvas("view");
  const { x, y, h: height, bearing, covered } = eye;
  $("side").hidden = t > harbor || covered;
  $("side").textContent = side === 1 ? "Look left" : "Look right";
  if (t > harbor) {
    sky(g, w, h, true);
    for (let j = 0; j < 8; j++) {
      const a = h * (0.57 + 0.033 * j);
      const wave = Array.from(
        { length: 100 },
        (_, i) => a + 3 * Math.cos(0.22 * i + j * 0.76) + 1.32 * Math.sin(0.93 * i + j),
      );
      silhouette(g, w, h, wave, "#285063", "#8bb6b866", 1);
    }
    for (let i = 0; i < 16; i++) {
      const cx = (w * i) / 15,
        cy = h * (0.63 - 0.11 * Math.sin(i * 0.4));
      tint(g, cx, cy, h * 0.136, "#ffd78c77");
      circle(g, cx, cy, 1.2 + Math.sin(i * 0.21) * 0.75, "#ffda91");
    }
    $("bearing").textContent = t >= arrival ? "North Pole station" : "Beyond the railway";
    $("distance").textContent = "Imagined route";
    $("view").setAttribute(
      "aria-label",
      "Decorative trail of lights over the sea. The journey north of Bodø is imaginary.",
    );
    return;
  }
  if (covered) {
    g.fillStyle = "#0a1928";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 6; i++) {
      const x = ((i + 0.5) * w) / 6;
      tint(g, x, h * 0.34, h * 0.66, "#f6c37d36");
      circle(g, x, h * 0.34, 4, "#ebc17c87");
    }
    label(g, "Carriage reflections", w / 2, h * 0.56, "center", "#fbdfb9", "italic 20px Georgia");
    $("bearing").textContent = "Covered section";
    $("distance").textContent = "View obscured";
    $("view").setAttribute("aria-label", "Covered section. No direct view.");
    return;
  }
  sky(g, w, h, false);
  const direction =
    compass[Math.round((bearing * 16) / TAU) % 16] +
    " · " +
    String(Math.round(bearing / deg) % 360).padStart(3, "0") +
    "°";
  const windowName = side === 1 ? "Right window" : "Left window";
  $("bearing").textContent = windowName + " · " + direction;
  $("distance").textContent = "0.4–25 km";
  $("view").setAttribute(
    "aria-label",
    "Sketch of the terrain in the " +
      windowName.toLowerCase() +
      ", facing " +
      direction +
      ". Scaled to fit.",
  );
  const fx = Math.sin(bearing),
    fy = Math.cos(bearing),
    n = 256;
  const layers = [],
    ranges = [25000, 11500, 7900, 4700, 2850, 1480, 400];
  const faces = ["#9badc3", "#8199ad", "#648198", "#476a81", "#325362", "#1b394a"];
  const rims = ["#eff3ef", "#e2ebed", "#c7dee5", "#90b6c4", "#70a59f", "#5d8d92"];
  let peak = 0.17;
  for (let b = 0; b < ranges.length - 1; b++) {
    const strip = [];
    for (let j = 0; j <= n; j++) {
      const right = (j / n - 0.5) / 0.801,
        dx = fx + right * fy,
        dy = fy - right * fx;
      let highest = -0.065;
      for (let d = ranges[b + 1]; d < ranges[b]; d += 160) {
        const z = ground(x + d * dx, y + d * dy);
        if (Number.isFinite(z)) highest = Math.max(highest, (z - height - 13.8) / d);
      }
      peak = Math.max(peak, highest);
      strip.push(highest);
    }
    layers.push(strip);
  }
  for (const [i, strip] of layers.entries()) {
    const ys = strip.map((r) => h * (0.816 - (0.61 * r) / peak));
    silhouette(g, w, h, ys, faces[i], rims[i], i < 3 ? 1.8 : 1.15);
  }
}
let chartTarget;
function chart(t, k, eye) {
  const { g, w, h } = fitCanvas("chart");
  const start = 36,
    end = w - 7,
    base = h - 21;
  const small = "11px Arial";
  const lab = (s, x, y, align = "left") => label(g, s, x, y, align, "#aac4ca", small, false);
  if (t > harbor) {
    $("measure").textContent = "The imaginary leg";
    $("height").textContent = t >= arrival ? "At rest" : "Northbound";
    $("hint").textContent =
      "The magic begins at Bodø. There is no railway elevation beyond the harbor.";
    const left = 10,
      right = w - 10,
      baseline = h * 0.52;
    const project = (time) => left + ((right - left) * (time - harbor)) / (duration - harbor);
    chartTarget = (x) =>
      Math.round(lerp(harbor, duration, clamp((x - left) / (right - left), 0, 1)));
    line(
      g,
      [
        [left, baseline],
        [right, baseline],
      ],
      "#6f989d",
      2,
      [4, 6],
    );
    line(
      g,
      [
        [left, baseline],
        [project(t), baseline],
      ],
      gold,
      2.4,
      [4, 6],
    );
    for (const [i, entry] of chapters.slice(3).entries()) {
      const x = project(entry[0]),
        y = baseline + (i % 2 === 0 ? -20 : 20);
      circle(g, x, baseline, 3.4, deep, cream, 1.4);
      label(
        g,
        chapterLabels[i + 3],
        x,
        y,
        i === 0 ? "left" : i === 4 ? "right" : "center",
        "#c5dedd",
        "12px Arial",
        false,
      );
    }
    pin(g, project(t), baseline);
    $("chart").setAttribute(
      "aria-label",
      "Imaginary film route from Bodø through Lofoten and Svalbard to the North Pole.",
    );
    return;
  }
  $("measure").textContent = "Ground near the railway";
  $("height").textContent = eye.covered
    ? "Covered"
    : eye.h < 5
      ? "Near sea level"
      : "≈ " + Math.max(5, Math.round(eye.h / 10) * 10) + " m";
  $("hint").textContent = eye.raised
    ? "Raised line · Ground beneath a bridge can be lower than the rails."
    : "50 m terrain grid · Gaps mark covered sections. Select the profile to travel.";
  $("chart").setAttribute(
    "aria-label",
    "The ground rises from Mo i Rana to approximately 680 metres on Saltfjellet and falls to the coast at Rognan. Current position " +
      $("height").textContent +
      ".",
  );
  const xFor = (km) => start + ((end - start) * (km - rail.start)) / (rail.end - rail.start);
  const yFor = (z) => base - ((base - 9) * z) / 740;
  chartTarget = (x) =>
    Math.round(
      interpolate(
        railClock,
        lerp(rail.start, rail.end, clamp((x - start) / (end - start), 0, 1)),
        1,
      )[0],
    );
  for (const height of [0, 300, 600]) {
    const y = yFor(height);
    line(
      g,
      [
        [start, y],
        [end, y],
      ],
      "#8eb7c43b",
      0.8,
      height ? [2, 4] : [],
    );
    lab(height ? String(height) : "0 m", 0, y);
  }
  const body = g.createLinearGradient(0, 5, 0, base + 5);
  body.addColorStop(0, "#93d7ca9f");
  body.addColorStop(1, "#3c758b4a");
  let path = [];
  const drawPart = () => {
    if (!path.length) return;
    g.beginPath();
    g.moveTo(path[0][0], base);
    for (const p of path) g.lineTo(...p);
    g.lineTo(path.at(-1)[0], base);
    g.closePath();
    g.fillStyle = body;
    g.fill();
    line(g, path, mint, 1.35);
    path = [];
  };
  rail.points.forEach(([, , z], i) => {
    if (z === null) drawPart();
    else path.push([xFor(Math.min(rail.start + i * rail.step, rail.end)), yFor(z)]);
  });
  drawPart();
  for (const [a, b] of rail.covered) {
    const u = xFor(a),
      v = xFor(b);
    g.fillStyle = "#9eb6bd73";
    g.fillRect(u, base + 3, Math.max(1, v - u), 2);
  }
  const x = xFor(k);
  line(
    g,
    [
      [x, 4],
      [x, base + 4],
    ],
    gold,
    1.35,
  );
  if (!eye.covered && eye.h !== null) circle(g, x, yFor(eye.h), 4.1, gold, deep, 1.3);
  lab("Mo i Rana", start, base + 15);
  lab(w < 380 ? "680 m" : "Saltfjellet · 680 m", xFor(rail.peak), base + 15, "center");
  lab("Rognan", xFor(647.76), base + 15, "center");
  lab("Bodø", end, base + 15, "right");
}

// Labels describe the proposed passage. The chapter and performance prose
// comes directly from the guide so a change of timing can't leave old copy.
const stops = [
  [0, "Mo i Rana"],
  [180, "Ranelva"],
  [295, "Skonseng"],
  [615, "Ørtfjell"],
  [825, "Dunderland"],
  [1230, "Bolna"],
  [1440, "The Arctic Circle"],
  [1520, "Saltfjellet"],
  [1890, "Lønsdal"],
  [2580, "Røkland"],
  [2940, "Rognan"],
  [3040, "Beyond Rognan"],
  [3390, "Nervatnet"],
  [3481, "Finneid"],
  [3540, "Fauske"],
  [3765, "Valnesfjord"],
  [reviewEnd, "Oteråga"],
  [4080, "Tverlandet"],
  [4230, "Mørkved"],
  [harbor, "Bodø harbor"],
  [4510, "Out to sea"],
  [5220, "Lofoten"],
  [5570, "Open water"],
  [6900, "Svalbard"],
  [7980, "The ice edge"],
  [8580, "The lanterns"],
  [9660, "Workshop roofs"],
  [arrival, "North Pole station"],
  [10440, "Six quiet minutes"],
];
function jumpButton(parent, time, name, subtitle, details) {
  const button = document.createElement("button");
  button.type = "button";
  button.title = name + " · " + clock(time);
  const timeLabel = document.createElement("time");
  timeLabel.textContent = subtitle;
  timeLabel.dateTime = clock(time);
  button.append(timeLabel);
  const title = document.createElement(details ? "strong" : "span");
  title.textContent = name;
  button.append(title);
  if (details) {
    const extra = document.createElement("span");
    extra.textContent = details;
    button.append(extra);
  }
  button.addEventListener("click", () => {
    go(time);
    if (window.matchMedia("(max-width:800px)").matches)
      $("episode").scrollIntoView({ block: "start" });
  });
  $(parent).append(button);
  return button;
}
function tick(time, kind) {
  const dot = document.createElement("span");
  dot.className = "tick " + kind;
  dot.style.left = (100 * time) / duration + "%";
  $("ticks").append(dot);
}
const chapterButtons = chapters.map(([time], i) => {
  tick(time, "chapter");
  return jumpButton("chapters", time, chapterLabels[i], clock(time).slice(0, 5));
});
const visitButtons = visits.map(([a, b, place], i) => {
  tick(a, "visit");
  return jumpButton("visits", a, visitTitles[i], clock(a), place + " · " + (b - a) + " s");
});
const visited = visits.reduce((s, [a, b]) => s + b - a, 0);
$("visittime").textContent =
  Math.floor(visited / 60) + " min " + (visited % 60) + " s on the glass";
let current = scene[1],
  whole = false,
  playing = false,
  redraw = 0;
const iChapter = (t) => chapters.findLastIndex(([start]) => start <= t);
function show() {
  const t = current,
    k = interpolate(railClock, t)[1],
    eye = eyeAt(k);
  const ch = iChapter(t);
  const visit = visits.findIndex(([a, b]) => t >= a && t < b);
  const b24 = t >= scene[0] && t <= scene[2];
  const review = t >= scene[0] && t < reviewEnd;
  const offset = t - scene[0];
  const shot = review && side === 1 && windowScenes.find(([a, b]) => offset >= a && offset < b);
  const location = stops.findLast(([a]) => t >= a)[1];
  const episode = $("episode");
  episode.classList.toggle("magic", visit >= 0);
  let place = location,
    prose = chapters[ch][2],
    banner =
      "Chapter " +
      (ch + 1) +
      " of 8 · " +
      (t <= harbor ? "Rail km " + k.toFixed(1) : "Imaginary route");
  if (visit >= 0) {
    const [a, b, where, action] = visits[visit];
    banner = "Pip " + (visit + 1) + " of 5 · " + where + " · " + (b - a) + " s";
    place = visitTitles[visit];
    prose = action;
  } else if (b24) {
    prose =
      "Between two tunnels, the right window opens over the lake. Five real ridge profiles frame a miniature village, a separate viaduct and a lantern-lit landing.";
    if (side === -1)
      prose =
        "Across the aisle, a low ridge interrupts the sight line. Switch back to the right window for the eastward view over Nervatnet used in the miniature.";
  } else if (shot) {
    prose = shot[2];
  } else if (t >= 10440) {
    prose =
      "The whistle and the reindeer have gone quiet. Leave the last six minutes for the carriage settling at the platform, slow breath and falling snow.";
  } else if (t <= harbor && eye.covered) {
    prose =
      "The hillside closes over the line. The pane becomes a mirror for a moment. The terrain profile breaks here so we can see where the train goes under cover.";
  } else if (t >= 1515 && t < 1890) {
    prose =
      "The sampled ground reaches about 680 metres on Saltfjellet. Keep some open snow between the Arctic Circle marker and the next trees.";
  } else if (t >= 1890 && t < 2940) {
    prose =
      "At Lønsdal the station sits 511 metres above sea level. Pines return as the train descends through the valley, almost to the water at Rognan.";
  } else if (t >= 3765 && t < 3788) {
    prose =
      "A second opening on our right near Valnesfjord. Compare the two windows as the track curls along the shore, then swing back to the hills.";
  } else if (review && side === 1 && t >= 3788 && t < 3874) {
    prose =
      "The track bends back toward the light. The miniature widens this glimpse of water for the lighthouse. Watch the moon and its reflection move together.";
  } else if (review && side === 1 && t >= 3874) {
    prose =
      "Compare the skyline above the fox and mill with the high ground on this side of the line. The miniature softens the turns and adds its own stream.";
  } else if (t > scene[2] && t < harbor) {
    prose =
      "The line swings west after Fauske. Our window turns toward the hills. Look left to compare the broad fjord across the aisle with the view on our right.";
  } else if (t >= 180 && t < 1440) {
    prose =
      "The track follows the changing valley up from Mo i Rana. Keep the river glimpses between trees and let the spruce thin as we climb toward the plateau.";
  }
  episode.textContent = review ? "B27 · Rail km " + k.toFixed(1) : banner;
  const screening = films.find(([a, b]) => t >= a && t < b);
  const clip = screening && document.querySelector(screening[2]);
  if (clip && !clip.hash) {
    const [start, , , film] = screening;
    const elapsed = t - start;
    const stamp = clock(elapsed).slice(3);
    const link = document.createElement("a");
    link.href = clip.href + "#t=" + elapsed;
    link.textContent = "Play " + stamp;
    link.setAttribute("aria-label", `Play ${film} from ${stamp} in the right window`);
    episode.append(link);
  }
  $("place").textContent = place;
  $("notes").textContent = prose;
  $("stamp").textContent = clock(t);
  $("scrub").value = t;
  $("scrub").setAttribute("aria-valuetext", clock(t) + " · " + place);
  $("ticks").style.setProperty("--progress", (100 * t) / duration + "%");
  chapterButtons.forEach((b, i) => b.setAttribute("aria-current", i === ch));
  visitButtons.forEach((b, i) => b.setAttribute("aria-current", i === visit));
  const { g, w, h } = fitCanvas("map");
  targets = [];
  pathTargets = [];
  $("region").textContent = whole ? "High Arctic" : "Nordland";
  $("mapkey").classList.toggle("sea", whole);
  $("map").setAttribute(
    "aria-label",
    whole
      ? "Whole journey from Mo i Rana to the North Pole, via Lofoten and Svalbard."
      : "Route from Mo i Rana north over Saltfjellet, then west to Bodø. Amber fan indicates the view.",
  );
  $("extent").textContent = whole
    ? t > harbor
      ? "Return to Bodø"
      : "Railway detail"
    : "Whole journey";
  if (whole) polarMap(g, w, h, k, t);
  else localMap(g, w, h, eye);
  windowView(eye, t);
  chart(t, k, eye);
}
function repaint() {
  if (!redraw)
    redraw = requestAnimationFrame(() => {
      redraw = 0;
      show();
    });
}
function seek(t) {
  const next = clamp(Math.round(t), 0, duration);
  if (current > harbor !== next > harbor) whole = next > harbor;
  current = next;
  repaint();
}
function stop() {
  playing = false;
  $("play").setAttribute("aria-label", "Play route at 60 times normal speed");
  $("play").title = "Play the route at one minute per second";
  $("play").querySelector("path").setAttribute("d", "M5 3L17 10 5 17Z");
}
function go(t) {
  stop();
  whole = t > harbor;
  side = 1;
  seek(t);
}
$("play").addEventListener("click", () => {
  if (playing) {
    stop();
    return;
  }
  if (current === duration) go(0);
  playing = true;
  $("play").setAttribute("aria-label", "Pause");
  $("play").title = "Pause";
  $("play").querySelector("path").setAttribute("d", "M4 3h4v14H4zM12 3h4v14h-4z");
  let previous = performance.now(),
    elapsed = 0;
  const start = current;
  function animate(now) {
    if (!playing) return;
    elapsed += Math.min(250, now - previous);
    previous = now;
    const t = Math.round(start + elapsed * 0.06);
    if (t !== current) seek(t);
    if (t >= duration) stop();
    else requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
});
$("side").addEventListener("click", () => {
  stop();
  side *= -1;
  whole = false;
  repaint();
});
$("landing").addEventListener("click", () => go(scene[0]));
$("extent").addEventListener("click", () => {
  stop();
  if (whole && current > harbor) go(harbor);
  else {
    whole = !whole;
    repaint();
  }
});
$("scrub").addEventListener("input", (e) => {
  stop();
  seek(+e.currentTarget.value);
});
$("chart").addEventListener("click", (e) => go(chartTarget(e.offsetX)));
$("map").addEventListener("click", (e) => {
  const x = e.offsetX,
    y = e.offsetY;
  const point = targets.find((p) => x >= p.x && x <= p.x + p.w && y >= p.y && y <= p.y + p.h);
  if (point) {
    go(point.t);
    return;
  }
  let nearest = 24,
    at = null;
  for (const [a, b, ref] of pathTargets) {
    const dist = Math.hypot(a - x, b - y);
    if (dist < nearest) {
      at = ref;
      nearest = dist;
    }
  }
  if (at !== null) go(whole ? at : interpolate(railClock, at, 1)[0]);
});
new ResizeObserver(repaint).observe($("map"));
new ResizeObserver(repaint).observe($("view"));
function openCue() {
  const id = location.hash.slice(1);
  if (/^pip-[1-5]$/.test(id)) go(visits[Number(id.at(-1)) - 1][0]);
  else if (id === "peak") go(1560);
  else if (id === "b24") go(scene[1]);
  else if (["b25", "b26", "b27"].includes(id)) go(scene[0]);
  else if (id === "pole") go(arrival);
  else if (/^t=\d+$/.test(id)) go(Number(id.slice(2)));
}
window.addEventListener("hashchange", openCue);
openCue();
show();
