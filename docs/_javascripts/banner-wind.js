/* Wind animation behind the announcement banner.

   Particles drift through the ERA5 250 hPa wind over the North Atlantic on
   1 Oct 2025, the same field as the "East vs West" page on aerostats.ch.
   The method is Cameron Beccario's earth (github.com/cambecc/earth). Each
   frame moves every particle along the wind and draws the step as a short
   line. Older lines fade a little each frame, which leaves the trails.

   The field (_static/banner-wind.json) spans 80°W to 14°E and 38°N to 59°N.
   It is stretched to fill the bar, so the picture works as decoration.
   The particles use the banner's text colour, which follows light and dark
   mode by itself. */
(function () {
  var DATA_URL = new URL("../_static/banner-wind.json", document.currentScript.src);
  var FRAME_MS = 50;        // 20 frames per second
  var MAX_AGE = 90;         // frames before a particle starts again elsewhere
  var FADE = 0.94;          // share of the old trails kept each frame
  var SPEED = 0.055;        // pixels moved per frame for each m/s of wind
  var DENSITY = 1 / 200;    // particles per square pixel of banner
  var ALPHA = [0.12, 0.22, 0.32, 0.42, 0.52];  // line opacity, slow to fast wind

  var canvas = document.createElement("canvas");
  canvas.className = "jfb-wind";
  canvas.setAttribute("aria-hidden", "true");
  var ctx = canvas.getContext("2d");
  var wind = null;
  var particles = [];
  var width = 0;
  var height = 0;
  var visible = true;
  var last = 0;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Wind at a pixel in m/s (u towards east, v towards north), blended
  // from the four surrounding grid points. Grid row 0 is the northern edge.
  function windAt(x, y) {
    var col = (x / width) * (wind.nx - 1);
    var row = (y / height) * (wind.ny - 1);
    var c0 = Math.floor(col);
    var r0 = Math.floor(row);
    var c1 = Math.min(c0 + 1, wind.nx - 1);
    var r1 = Math.min(r0 + 1, wind.ny - 1);
    var fx = col - c0;
    var fy = row - r0;
    function blend(grid) {
      return grid[r0][c0] * (1 - fx) * (1 - fy) + grid[r0][c1] * fx * (1 - fy) +
             grid[r1][c0] * (1 - fx) * fy + grid[r1][c1] * fx * fy;
    }
    return { u: blend(wind.u), v: blend(wind.v) };
  }

  function respawn(p) {
    p.x = Math.random() * width;
    p.y = Math.random() * height;
    p.age = Math.floor(Math.random() * MAX_AGE);
  }

  // Match the canvas to the banner and scatter a fresh set of particles.
  function resize() {
    var banner = canvas.parentNode;
    if (!banner || !wind) return;
    var dpr = window.devicePixelRatio || 1;
    width = banner.clientWidth;
    height = banner.clientHeight;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    particles = [];
    var count = Math.round(width * height * DENSITY);
    for (var i = 0; i < count; i++) {
      var p = {};
      respawn(p);
      particles.push(p);
    }
    if (still) {
      // Reduced motion: draw one still picture of the trails.
      for (var n = 0; n < 60; n++) step();
    }
  }

  // One frame: fade the old trails, then move and draw every particle.
  function step() {
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = "destination-in";
    ctx.fillStyle = "rgba(0, 0, 0, " + FADE + ")";
    ctx.fillRect(0, 0, width, height);
    ctx.globalCompositeOperation = "source-over";
    ctx.strokeStyle = getComputedStyle(canvas).color;
    ctx.lineWidth = 1.15;
    ctx.lineCap = "butt";  // flat ends, so steps join without dark dots

    // Sort the moves by wind speed so each opacity is one stroke call.
    var groups = ALPHA.map(function () { return []; });
    particles.forEach(function (p) {
      if (p.age++ > MAX_AGE) respawn(p);
      var w = windAt(p.x, p.y);
      var x = p.x + w.u * SPEED;
      var y = p.y - w.v * SPEED;
      if (x < 0 || x > width || y < 0 || y > height) {
        p.age = MAX_AGE + 1;  // left the banner, start again next frame
        return;
      }
      var speed = Math.min(1, Math.hypot(w.u, w.v) / wind.vmax);
      groups[Math.round(speed * (ALPHA.length - 1))].push([p.x, p.y, x, y]);
      p.x = x;
      p.y = y;
    });
    groups.forEach(function (lines, i) {
      ctx.globalAlpha = ALPHA[i];
      ctx.beginPath();
      lines.forEach(function (l) {
        ctx.moveTo(l[0], l[1]);
        ctx.lineTo(l[2], l[3]);
      });
      ctx.stroke();
    });
  }

  function loop(now) {
    requestAnimationFrame(loop);
    if (still || !visible || !wind || now - last < FRAME_MS) return;
    last = now;
    step();
  }

  // Pause while the banner is scrolled out of view.
  new IntersectionObserver(function (entries) {
    visible = entries[0].isIntersecting;
  }).observe(canvas);

  // Instant navigation swaps the banner on every page change. Move the
  // canvas into the new banner so the animation carries on.
  function attach() {
    var banner = document.querySelector(".md-banner");
    if (!banner || canvas.parentNode === banner) return;
    banner.prepend(canvas);
    resize();
  }

  fetch(DATA_URL)
    .then(function (response) { return response.json(); })
    .then(function (data) {
      wind = data;
      document$.subscribe(attach);
      window.addEventListener("resize", resize);
      requestAnimationFrame(loop);
    });
})();
