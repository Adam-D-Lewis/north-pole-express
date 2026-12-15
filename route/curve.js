/* A staging diagram for visit three. In plan, +x is right and +y forward
   at the quay. A single centreline fixes car placement and the view. */
"use strict";
(() => {
  const details = $("curve"),
    slider = $("along");
  const speed = 6.18,
    spacing = 18,
    half = 8.3,
    lens = 0.801,
    margin = 0.06,
    turn = 105 * deg;
  const spread = Math.atan((0.5 - margin) / lens);
  let timer = 0;
  const repaintDiagram = () => {
    if (details.open) draw(+slider.value);
  };
  const radius = () => Number($("radius").value);
  function track(s, r) {
    const a = clamp(s / r, 0, turn),
      segment = s - r * a;
    return [r * (1 - Math.cos(a)) + segment * Math.sin(a), r * Math.sin(a) + segment * Math.cos(a), a];
  }
  function pass(time, r) {
    const s = (time - 7) * speed;
    const [x, y, heading] = track(s, r),
      c = Math.cos(heading),
      d = Math.sin(heading);
    const eye = [x + 1.1 * c, y - 1.1 * d],
      bearing = heading + rail.angle;
    const cars = [];
    function project([u, v]) {
      const dx = u - eye[0],
        dy = v - eye[1];
      const depth = dx * Math.sin(bearing) + dy * Math.cos(bearing);
      const right = dx * Math.cos(bearing) - dy * Math.sin(bearing);
      return [0.5 + (lens * right) / depth, depth];
    }
    for (let j = 0; j <= 13; j++) {
      const distance = s + j * spacing;
      // Body chord through two bogies. Keep the ends of a car on its own axis.
      const back = track(distance - 5.6, r),
        front = track(distance + 5.6, r);
      const a = Math.atan2(front[0] - back[0], front[1] - back[1]);
      const u = (back[0] + front[0]) * 0.5,
        v = (back[1] + front[1]) * 0.5;
      function point(f, side = 0) {
        return [u + f * Math.sin(a) + side * Math.cos(a), v + f * Math.cos(a) - side * Math.sin(a)];
      }
      const [screen, z] = project(point(0));
      cars.push({
        point,
        a,
        u,
        v,
        visible: z > 0 && screen > margin && screen < 1 - margin,
        engine: j === 13,
      });
    }
    return { s, r, eye, bearing, cars, project };
  }
  function outline(state) {
    const { g, w, h } = fitCanvas("overhead"),
      { r, eye, bearing, cars } = state;
    g.fillStyle = "#0d2530";
    g.fillRect(0, 0, w, h);
    const scale = Math.min((h - 61) / (r + 129), (w - 72) / 308);
    const place = ([x, y]) => [w * 0.5 + (x - 131) * scale, h - 21 - (y + 61) * scale];
    const [ex, ey] = place(eye),
      angle = bearing - Math.PI / 2;
    for (let i = -120; i < 520; i += 50) {
      line(g, [place([i, -180]), place([i, 370])], "#32495674", 0.8);
      line(g, [place([-200, i]), place([500, i])], "#32495674", 0.8);
    }
    const rad = 295 * scale;
    const gradient = g.createRadialGradient(ex, ey, 0, ex, ey, rad);
    gradient.addColorStop(0, "#ffc96a83");
    gradient.addColorStop(1, "#efbe6608");
    g.beginPath();
    g.moveTo(ex, ey);
    g.arc(ex, ey, rad, angle - spread, angle + spread);
    g.closePath();
    g.fillStyle = gradient;
    g.fill();
    g.strokeStyle = "#f3c186a1";
    g.lineWidth = 1;
    g.stroke();
    line(
      g,
      Array.from({ length: 320 }, (_, i) => place(track(i * 2 - 120, r))),
      "#8bafbb",
      2.1,
    );
    const edge = place(track(0, r)),
      center = place([r, 0]);
    line(g, [edge, center], "#91b1b68a", 1, [3, 4]);
    circle(g, ...center, 2, "#b7cecd");
    label(g, r + " m", (edge[0] + center[0]) / 2, edge[1] + 11, "center", "#c0dcde", "11px Arial");
    for (const car of cars) {
      line(g, [place(car.point(-half)), place(car.point(half))], deep, 7);
      line(
        g,
        [place(car.point(-half + 1.3)), place(car.point(half - 1.3))],
        car.visible ? gold : car.engine ? "#f6a17b" : "#79a2ab",
        4.8,
      );
    }
    const [tx, ty] = place(cars.at(-1).point(0));
    circle(g, tx, ty, 4.7, "#f1ad68", deep);
    label(g, "Engine", Math.min(tx + 12, w - 46), ty - 14, "left", cream, "12px Arial");
    circle(g, ex, ey, 5, mint, deep, 1.2);
    label(g, "Our seat", ex - 11, ey, "right", mint, "12px Arial");
  }
  function picture(state) {
    const { g, w, h } = fitCanvas("projection"),
      { project, cars, s, r } = state;
    sky(g, w, h, false);
    const horizon = h * 0.54;
    const water = g.createLinearGradient(0, horizon, 0, h);
    water.addColorStop(0, "#263e54");
    water.addColorStop(1, "#0e2333");
    g.fillStyle = water;
    g.fillRect(0, horizon, w, h);
    for (let j = 0; j < 146; j++) {
      const x = w * (Math.cos(j * 17.38) * 0.5 + 0.5),
        y = horizon + (h - horizon) * (j / 146) ** 1.14;
      line(
        g,
        [
          [x - 4 - j * 0.08, y],
          [x + 6 + j * 0.13, y],
        ],
        "#7da7b329",
        0.9,
      );
    }
    const moon = w * 0.235;
    for (let i = 0; i < 46; i++) {
      const x = moon + Math.cos(i * 0.51) * i * 0.31,
        y = horizon + 2.45 * i,
        span = 2 + Math.sin(i * 2.34) * 1.7 + i * 0.24;
      line(
        g,
        [
          [x - span, y],
          [x + span, y],
        ],
        "#f3dbb642",
        1.12,
      );
    }
    // The height, track, windows and reflections all share the same camera.
    function view(point, up) {
      const [x, z] = project(point);
      return [x * w, horizon + ((2.35 - up) * lens * w) / z];
    }
    g.save();
    g.beginPath();
    g.rect(w * margin, 0, w * (1 - 2 * margin), h);
    g.clip();
    const railPath = Array.from({ length: 179 }, (_, i) => view(track(s + 120 + i * 2, r), 0));
    line(g, railPath, "#f1f8ef9a", 1);
    for (const car of [...cars].reverse()) {
      if (car === cars[0]) continue;
      const [a, z] = project(car.point(0));
      if (z < 5 || a < -0.1 || a > 1.15) continue;
      const v = (t, y) => view(car.point(t, 1.5), y);
      const scale = (w * lens) / z;
      const side = [v(-half, 0.38), v(-half, 3.74), v(half, 3.74), v(half, 0.38)];
      g.beginPath();
      for (const p of side) g.lineTo(...p);
      g.closePath();
      g.fillStyle = car.engine ? "#162733" : "#963f31";
      g.fill();
      line(g, [v(-half, 3.76), v(half, 3.76)], "#c3d5d7", 0.52 * scale);
      line(g, [v(-half, 0.42), v(half, 0.42)], "#142533", 0.62 * scale);
      for (let i = 0; i < (car.engine ? 2 : 7); i++) {
        const f = 2.18 * i - 6.54;
        const p = v(f, 2.43);
        tint(g, ...p, scale * 2.7, "#ffe0916c");
        line(g, [v(f - 0.64, 2.43), v(f + 0.64, 2.43)], "#ffe297", 1.16 * scale);
        const [x, y] = v(f, -10.9);
        for (let j = 0; j < 11; j++) {
          const u = x + Math.cos(j * 1.8 + i) * 1.9;
          line(
            g,
            [
              [u - 1, y + (j - 4) * 2],
              [u + 1.8, y + (j - 4) * 2],
            ],
            "#ffc77542",
            1,
          );
        }
      }
      if (car.engine) {
        line(g, [v(3.8, 3.6), v(3.8, 5)], "#182830", 1.38 * scale);
        const p = v(half, 2.48);
        tint(g, ...p, scale * 6, "#ffd29396");
        circle(g, ...p, scale * 0.8, "#fff4cc");
      }
    }
    g.restore();
    g.fillStyle = "#101d2cbb";
    g.fillRect(0, 0, w * margin, h);
    g.fillRect(w * (1 - margin), 0, w * margin, h);
    for (const x of [margin, 1 - margin])
      line(
        g,
        [
          [x * w, 0],
          [x * w, h],
        ],
        "#e7c389a1",
        1.1,
      );
    const count = cars.filter((c) => c.visible).length;
    const name =
      count === 0
        ? "Engine out of view"
        : count === 1
          ? "Engine in view"
          : "Engine + " + (count - 1) + (count === 2 ? " coach" : " coaches");
    label(g, name, w / 2, h - 22, "center", cream, "15px Georgia");
    $("projection").setAttribute(
      "aria-label",
      name + " at " + (+slider.value).toFixed(1) + " seconds.",
    );
  }
  function draw(t) {
    const state = pass(t, radius());
    $("seconds").textContent = t.toFixed(1) + " s";
    outline(state);
    picture(state);
  }
  function assess() {
    let first = null,
      last = 0,
      max = 0;
    for (let i = 0; i <= 400; i++) {
      const t = i / 20,
        visible = pass(t, radius()).cars.filter((car) => car.visible).length;
      if (visible) {
        first = first ?? t;
        last = t;
        max = Math.max(max, visible);
      }
    }
    $("outcome").textContent = max
      ? "At this radius the engine centre clears the curtain for about " +
        (last - first).toFixed(1) +
        " seconds. " +
        (max > 1
          ? "At most " + max + " car centres fit in view, including the engine."
          : "No coach centre clears the curtain.")
      : "The engine never clears the forward curtain at this radius. A wider turn would need a longer train or a look farther forward.";
  }
  function pause() {
    cancelAnimationFrame(timer);
    timer = 0;
    $("trial").textContent = "Play 20 s";
  }
  $("trial").addEventListener("click", () => {
    if (timer) {
      pause();
      return;
    }
    stop();
    const start = performance.now();
    $("trial").textContent = "Pause";
    function frame(now) {
      const t = clamp((now - start) / 1000, 0, 20);
      slider.value = t;
      draw(t);
      if (t < 20) timer = requestAnimationFrame(frame);
      else pause();
    }
    timer = requestAnimationFrame(frame);
  });
  slider.addEventListener("input", () => {
    pause();
    repaintDiagram();
  });
  $("radius").addEventListener("change", () => {
    assess();
    repaintDiagram();
  });
  $("locate").addEventListener("click", () => {
    pause();
    visitButtons[2].click();
    $("episode").scrollIntoView({ block: "start" });
  });
  for (const cue of details.querySelectorAll('a[href^="#t="]')) {
    cue.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      pause();
      go(Number(cue.hash.slice(3)));
      $("episode").scrollIntoView({ block: "start" });
    });
  }
  details.addEventListener("toggle", () => {
    if (!details.open) pause();
    else {
      stop();
      assess();
      repaintDiagram();
    }
  });
  new ResizeObserver(repaintDiagram).observe($("overhead"));
  if (location.hash === "#curve") details.open = true;
})();
