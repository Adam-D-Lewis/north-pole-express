/* Follow B27 at normal speed. The surveyed railway in night.js stays separate.
   The plan uses the film's distance clock, wheelbase chords and camera offset. */
"use strict";
(() => {
  const details = $("bends"),
    movie = $("ride"),
    watch = document.querySelector(".watch"),
    slider = $("bend-time"),
    choices = [...details.querySelectorAll(".bend-header a")],
    cues = [...$("cues").children],
    fps = MODEL_TRACK.fps;
  const bearing = (angle) => ((Math.round(angle) + 360) % 360) + "°";
  const stamp = (t) => clock(t).slice(3);
  let key,
    model,
    frame,
    handle,
    failed = false;

  function interpolateAt(values, x) {
    const i = clamp(Math.floor(x), 0, values.length - 2);
    return lerp(values[i], values[i + 1], x - i);
  }
  function railAt(distance) {
    const x = distance - model.start,
      i = Math.floor(x);
    const [ax, ay] = model.points[i],
      [bx, by] = model.points[i + 1];
    return [lerp(ax, bx, x - i), lerp(ay, by, x - i)];
  }
  function coach(s, half) {
    const [a, b] = railAt(s - half),
      [c, d] = railAt(s + half);
    const yaw = Math.atan2(c - a, d - b),
      u = Math.sin(yaw),
      v = Math.cos(yaw);
    return {
      yaw,
      at: (along = 0, side = 0) => [
        (a + c) / 2 + along * u + side * v,
        (b + d) / 2 + along * v - side * u,
      ],
    };
  }

  function plan(cars, distance) {
    const engine = cars[0],
      seat = cars.at(-1);
    const { g, w, h } = fitCanvas("consist");
    // Keep the full track and both landmarks still as the train passes.
    const [[x0, y0], [x1, y1]] = model.bounds;
    const scale = Math.min((w - 44) / (x1 - x0), (h - 64) / (y1 - y0));
    const place = ([x, y]) => [
      w * 0.5 + scale * (x - (x0 + x1) / 2),
      h * 0.54 - scale * (y - (y0 + y1) / 2),
    ];
    const range = (a, b) =>
      Array.from({ length: Math.ceil((b - a) / 2) + 1 }, (_, i) =>
        place(railAt(Math.min(a + 2 * i, b))),
      );
    g.fillStyle = "#0d2530";
    g.fillRect(0, 0, w, h);
    const [ox, oy] = place([0, 0]),
      step = scale * 50;
    for (let x = ox % step; x < w; x += step)
      line(
        g,
        [
          [x, 0],
          [x, h],
        ],
        "#2b495675",
        0.85,
      );
    for (let y = oy % step; y < h; y += step)
      line(
        g,
        [
          [0, y],
          [w, y],
        ],
        "#2b495675",
        0.85,
      );

    const [ex, ey] = place(seat.at(0, MODEL_TRACK.seat));
    const angle = seat.yaw + MODEL_TRACK.angle - Math.PI / 2;
    const spread = Math.atan(0.44 / 0.801);
    const [enter, exit] = model.bore;
    const under = distance >= enter && distance <= exit;
    const rad = scale * (under ? 8 : 304);
    const light = g.createRadialGradient(ex, ey, 0, ex, ey, rad);
    light.addColorStop(0, "#ffc26b65");
    light.addColorStop(1, "#f5c68512");
    g.beginPath();
    g.moveTo(ex, ey);
    g.arc(ex, ey, rad, angle - spread, angle + spread);
    g.closePath();
    g.fillStyle = light;
    g.fill();
    g.strokeStyle = "#f5c685a3";
    g.lineWidth = 1;
    g.stroke();

    const [first, last, gap] = model.deck;
    const bridge = key === "trestle" ? "#ab8464" : "#8aa8bb";
    line(g, range(first, last), bridge, 14);
    for (let s = first; s <= last; s += gap) {
      const pier = coach(s, 0.5);
      line(
        g,
        [-1, 1].map((i) => place(pier.at(0, (i * 8.6) / scale))),
        bridge,
        2.6,
      );
    }
    for (const [a, b] of model.shelters) line(g, range(a, b), "#e0b581", 18);
    line(g, range(enter, exit), "#061620", 23);
    const track = model.points.filter((_, i) => i % 3 === 0).map(place);
    line(g, track, "#122c37", 7);
    line(g, track, "#7b99a6", 3);
    line(g, track, "#14313c", 1.2);
    line(g, range(enter, exit), "#071a27", 6);
    line(g, range(enter, exit), "#93adb8", 1.7, [2, 4]);
    const [tx, ty] = place(railAt(enter));
    for (const s of [enter, exit]) {
      const portal = coach(s, 0.5);
      line(
        g,
        [-1, 1].map((i) => place(portal.at(0, (i * 12) / scale))),
        "#d7e2e4",
        3,
      );
    }

    // These markers are fixed to the same scenery as the film.
    const [lx, ly] = place(model.landmark);
    g.save();
    g.translate(lx, ly);
    g.fillStyle = "#be5c3c";
    if (key === "trestle") {
      g.fillRect(-6, -3, 12, 8);
      line(
        g,
        [
          [-8, -3],
          [0, -8],
          [8, -3],
        ],
        cream,
        2,
      );
      g.fillStyle = gold;
      g.fillRect(-2, 0, 4, 5);
    } else {
      tint(g, 0, -5, 15, "#ffcb7666");
      g.fillRect(-3, -5, 6, 11);
      line(
        g,
        [
          [-3, 0],
          [3, 0],
        ],
        cream,
        3,
      );
      circle(g, 0, -6, 3.5, gold, cream);
    }
    g.restore();
    if (lx > 34 && lx < w - 34 && ly < h - 26)
      label(
        g,
        key === "trestle" ? "Barn" : "Lighthouse",
        lx,
        ly + 16,
        "center",
        cream,
        "12px Arial",
      );
    if (tx > 40 && tx < w - 40 && ty > 26)
      label(g, "Tunnel", tx, ty - 24, "center", cream, "12px Arial");
    for (let i = cars.length - 1; i >= 0; i--) {
      const car = cars[i],
        l = i === 1 ? 4.9 : 7.1;
      const ends = [place(car.at(-l)), place(car.at(l))];
      line(g, ends, deep, Math.max(4, scale * 6));
      line(
        g,
        ends,
        i === 0 ? gold : i === cars.length - 1 ? mint : "#ffe1ac",
        Math.max(2.4, scale * 3.4),
      );
    }
    // A short golden nose follows the engine through the tunnel.
    const nose = place(engine.at(8.4));
    line(g, [place(engine.at()), nose], gold, 3);
    circle(g, ...place(engine.at()), 5.7, gold, deep, 1.5);
    circle(g, ex, ey, 5.7, mint, deep, 1.5);
    label(g, "N", w - 21, 15, "center", mint, "bold 11px Arial");
    line(
      g,
      [
        [w - 21, 39],
        [w - 21, 24],
        [w - 25, 30],
        [w - 21, 24],
        [w - 17, 30],
      ],
      mint,
      1.6,
    );
    const end = 16 + 50 * scale;
    line(
      g,
      [
        [16, h - 20],
        [16, h - 16],
        [end, h - 16],
        [end, h - 20],
      ],
      mint,
      1.3,
    );
    label(g, "50 m", 16, h - 29, "left", mint, "11px Arial");
  }

  function showFrame(n) {
    frame = clamp(Math.round(n), model.first * fps, model.last * fps);
    if (!details.open) return;
    const t = frame / fps;
    const distance = interpolateAt(model.distance, (t - model.first) * 4);
    const cars = model.trucks.map(([offset, half]) => coach(distance + offset, half));
    const yaw = cars.at(-1).yaw / deg - model.heading;
    plan(cars, distance);
    slider.value = frame;
    $("film-time").textContent = stamp(t);
    slider.setAttribute("aria-valuetext", stamp(t));
    $("seat-heading").textContent = bearing(model.heading + yaw);
    $("engine-heading").textContent = bearing(cars[0].yaw / deg);
    const active = model.cues.findLastIndex((c) => frame >= Math.ceil(c * fps));
    cues.forEach((b, i) => b.setAttribute("aria-current", i === active));
    const message = describe(t, yaw);
    if ($("bend-note").textContent !== message) $("bend-note").textContent = message;
  }

  function describe(t, yaw) {
    const target = bearing(model.target);
    if (t >= model.cues.at(-1)) {
      const view = (model.target * deg + MODEL_TRACK.angle + TAU) % TAU;
      const facing = compass[Math.round((view * 16) / TAU) % 16];
      return `Our carriage is back on course at ${target}. The right window faces ${facing}.`;
    }
    if (t < model.turn[0])
      return "Approaching the right bend. Watch for the engine at the left curtain.";
    if (yaw < 1)
      return "The engine is on the bridge. Our carriage is just starting the right turn.";
    if (t < model.turn[1])
      return `We’ve turned ${Math.round(yaw)}° of the ${model.angle}° right bend. Its radius is ${model.radius} m.`;
    const left = Math.round(model.angle - yaw);
    if (left < 1)
      return "Our carriage has finished the full right turn. A gentler left turn follows.";
    return `We’ve turned ${left}° back to the left. The surveyed heading ahead is ${target}.`;
  }

  function jump(n) {
    showFrame(n);
    go(scene[0] + Math.floor(frame / fps));
    if (!failed && movie.readyState >= 1) movie.currentTime = frame / fps;
  }
  function choose(name) {
    movie.pause();
    key = name;
    model = MODEL_TRACK[key];
    slider.min = model.first * fps;
    slider.max = model.last * fps;
    for (const a of choices) a.setAttribute("aria-current", a.hash === "#" + key);
    cues.forEach((b, i) => {
      const time = b.querySelector("time") || document.createElement("time");
      time.dateTime = clock(model.cues[i]);
      time.textContent = stamp(model.cues[i]);
      b.prepend(time);
    });
    $("survey-link").href = "#t=" + (scene[0] + model.cues.at(-1));
    jump(model.cues[0] * fps);
  }
  function animate() {
    if (movie.paused) return;
    const step = (now, data) => {
      if (movie.paused || movie.seeking) return;
      const t = data?.mediaTime ?? movie.currentTime;
      if (t >= model.last) {
        movie.pause();
        jump(model.last * fps);
      } else {
        const previous = Math.floor(frame / fps);
        showFrame(t * fps);
        if (Math.floor(frame / fps) !== previous) go(scene[0] + Math.floor(frame / fps));
        animate();
      }
    };
    handle = movie.requestVideoFrameCallback
      ? movie.requestVideoFrameCallback(step)
      : requestAnimationFrame(step);
  }
  function cancel() {
    if (movie.cancelVideoFrameCallback) movie.cancelVideoFrameCallback(handle);
    else cancelAnimationFrame(handle);
  }
  function toggle() {
    if (!movie.paused) return movie.pause();
    stop();
    if (frame >= model.last * fps) jump(model.first * fps);
    movie.play().catch((e) => {
      if (e.name !== "AbortError")
        $("bend-note").textContent = "Playback paused. Press Play to try again.";
    });
  }
  $("run-bend").onclick = toggle;
  movie.onclick = toggle;
  $("speaker").onclick = () => {
    movie.muted = !movie.muted;
    $("speaker").textContent = movie.muted ? "Unmute" : "Mute";
  };
  // Only offer timed playback when the optional local render is available.
  movie.onloadedmetadata = () => {
    watch.href = movie.src;
    if (key) jump(frame);
    repaint();
  };
  movie.onplay = () => {
    $("run-bend").textContent = "Pause";
    cancel();
    animate();
  };
  movie.onpause = () => {
    $("run-bend").textContent = "Play";
    cancel();
  };
  movie.onseeked = () => {
    cancel();
    if (!movie.paused) animate();
  };
  movie.onerror = () => {
    failed = true;
    watch.href = "#trestle";
    watch.textContent = "B27 diagrams";
    movie.remove();
    $("local-ride").hidden = false;
    $("run-bend").hidden = $("speaker").hidden = true;
    repaint();
  };
  movie.src = "../motion/B27-across-the-sound.mp4";
  slider.oninput = () => jump(+slider.value);
  cues.forEach((b, i) => (b.onclick = () => jump(Math.ceil(model.cues[i] * fps))));
  $("survey-link").onclick = (e) => {
    e.preventDefault();
    movie.pause();
    go(scene[0] + model.cues.at(-1));
    $("episode").scrollIntoView({ block: "start" });
  };
  $("play").addEventListener("click", () => movie.pause());
  details.addEventListener("toggle", () => {
    if (!details.open) movie.pause();
    else if (!key) choose("trestle");
    else showFrame(frame);
  });
  new ResizeObserver(() => {
    if (key && details.open) showFrame(frame);
  }).observe($("consist"));
  function fromHash() {
    const id = location.hash.slice(1);
    if (!["trestle", "viaduct", "bends"].includes(id)) return;
    details.open = true;
    choose(id === "bends" ? "trestle" : id);
    requestAnimationFrame(() => details.scrollIntoView({ block: "center" }));
  }
  window.addEventListener("hashchange", fromHash);
  for (const a of document.querySelectorAll('a[href="#trestle"], a[href="#viaduct"]')) {
    a.addEventListener("click", () => {
      if (a.hash === location.hash) fromHash();
    });
  }
  fromHash();
})();
