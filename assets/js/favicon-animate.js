/*
 * Animated favicon: the "CG" monogram, drawn on a canvas and swapped in as the tab icon.
 *
 * It only animates while the visitor is on ANOTHER tab (so it never distracts from the page).
 * Loop of 4.2 s: a ruler marker sweeps across, bits drop in and settle into the letters, then a
 * shimmer passes over them. Back on the page, the original static icons return.
 *
 *   PortfolioFavicon.start();               // animate now
 *   PortfolioFavicon.stop();                // restore the static icons
 *   PortfolioFavicon.animateWhenHidden();   // start and stop with tab visibility (called automatically)
 *
 * Respects prefers-reduced-motion: the favicon then stays static.
 */
(function () {
  var SIZE = 64, FPS = 15, LOOP = 4200;
  var BLUE = '#1d44b5', WHITE = '#ffffff', AMBER = '#f0b429';

  var canvas = document.createElement('canvas'); canvas.width = canvas.height = SIZE;
  var ctx = canvas.getContext('2d');
  var layer = document.createElement('canvas'); layer.width = layer.height = SIZE;
  var lctx = layer.getContext('2d');
  var CLOCK_URL = document.currentScript ? document.currentScript.src.replace('favicon-animate.js', 'favicon-clock.js') : '';
  var timer = null, clock = null, startTime = 0, animLink = null, saved = null, targets = null, running = false;

  function reduced() { return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; }
  function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function ease(t) { return 1 - Math.pow(1 - t, 3); }
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  function tile() {
    ctx.clearRect(0, 0, SIZE, SIZE);
    ctx.fillStyle = BLUE; ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(0, 0, SIZE, SIZE, 14); else ctx.rect(0, 0, SIZE, SIZE);
    ctx.fill();
  }

  function setFont(c) {
    c.font = '900 40px Archivo, "Arial Narrow", Arial, sans-serif';
    if ('fontStretch' in c) c.fontStretch = 'condensed';
    c.textAlign = 'center'; c.textBaseline = 'middle';
  }

  function drawLetters(c, alpha) {
    setFont(c); c.globalAlpha = alpha; c.fillStyle = WHITE; c.fillText('CG', SIZE / 2, SIZE / 2 + 1); c.globalAlpha = 1;
  }

  // The points the falling bits settle on: every second pixel that belongs to a letter.
  function buildTargets() {
    var c = document.createElement('canvas'); c.width = c.height = SIZE; var x = c.getContext('2d');
    drawLetters(x, 1);
    var d = x.getImageData(0, 0, SIZE, SIZE).data, pts = [], r = rng(7);
    for (var y = 0; y < SIZE; y += 2) for (var px = 0; px < SIZE; px += 2) {
      if (d[(y * SIZE + px) * 4 + 3] > 140) pts.push({ x: px, y: y, sx: r() * SIZE, sy: -r() * 46 - 4, d: r() * 0.3 + (y / SIZE) * 0.2 });
    }
    return pts;
  }

  function ruler(p) {                                        // marker sweeping along a ruler at the bottom
    var mx = clamp(p / 0.22) * SIZE;
    for (var x = 2; x < SIZE; x += 4) {
      ctx.fillStyle = x < mx ? WHITE : 'rgba(255,255,255,.35)';
      ctx.fillRect(x, 58, 1, (x - 2) % 16 === 0 ? 5 : 3);
    }
    if (p < 0.22) { ctx.fillStyle = AMBER; ctx.fillRect(mx - 1, 52, 2, 11); }
  }

  function frame(now) {
    var p = ((now - startTime) % LOOP) / LOOP;
    tile();
    if (p < 0.24) ruler(p);
    if (p >= 0.18 && p < 0.72) {                              // bits fall in and settle
      var t = clamp((p - 0.18) / 0.5);
      for (var i = 0; i < targets.length; i++) {
        var q = targets[i], k = ease(clamp((t - q.d) / 0.5));
        ctx.fillStyle = 'rgba(255,255,255,' + (0.45 + 0.55 * k) + ')';
        ctx.fillRect(Math.round(q.sx + (q.x - q.sx) * k), Math.round(q.sy + (q.y - q.sy) * k), 2, 2);
      }
    }
    if (p >= 0.66) {                                          // solid letters, shimmer, fade for a clean loop
      var a = clamp((p - 0.66) / 0.08) * (1 - clamp((p - 0.95) / 0.05));
      lctx.clearRect(0, 0, SIZE, SIZE); drawLetters(lctx, a);
      var sx = -20 + clamp((p - 0.74) / 0.18) * (SIZE + 40), g = lctx.createLinearGradient(sx - 12, 0, sx + 12, 0);
      g.addColorStop(0, 'rgba(240,180,41,0)'); g.addColorStop(0.5, AMBER); g.addColorStop(1, 'rgba(240,180,41,0)');
      lctx.globalCompositeOperation = 'source-atop'; lctx.fillStyle = g; lctx.fillRect(0, 0, SIZE, SIZE);
      lctx.globalCompositeOperation = 'source-over'; ctx.drawImage(layer, 0, 0);
    }
    publish();
  }

  function setIcon(url) {
    if (!animLink) {
      animLink = document.createElement('link'); animLink.rel = 'icon'; animLink.type = 'image/png'; animLink.sizes = '64x64';
    }
    var old = document.querySelectorAll("link[rel~='icon']");
    for (var i = 0; i < old.length; i++) if (old[i] !== animLink) old[i].parentNode.removeChild(old[i]);
    animLink.href = url;
    if (!animLink.parentNode) document.head.appendChild(animLink);
  }
  function publish() { setIcon(canvas.toDataURL('image/png')); }

  function clearTimer() {
    if (timer) { clearInterval(timer); timer = null; }
    if (clock) { clock.terminate(); clock = null; }
  }
  function tick() { frame(performance.now()); }
  function fallback() { clearTimer(); timer = setInterval(tick, 1000 / FPS); }
  function runClock() {
    if (!CLOCK_URL || !window.Worker) return fallback();
    try { clock = new Worker(CLOCK_URL); clock.onmessage = tick; clock.onerror = fallback; clock.postMessage(1000 / FPS); }
    catch (e) { fallback(); }
  }

  var api = {
    start: function () {
      if (running || reduced()) return;
      running = true;
      saved = Array.prototype.slice.call(document.querySelectorAll("link[rel~='icon']"));
      var go = function () { targets = targets || buildTargets(); startTime = performance.now(); runClock(); };
      if (document.fonts && document.fonts.load) document.fonts.load('900 40px Archivo').then(go, go); else go();
    },
    stop: function () {
      if (!running) return;
      running = false; clearTimer();
      if (animLink && animLink.parentNode) animLink.parentNode.removeChild(animLink);
      (saved || []).forEach(function (n) { if (!n.parentNode) document.head.appendChild(n); });
    },
    animateWhenHidden: function () {
      document.addEventListener('visibilitychange', function () { if (document.hidden) api.start(); else api.stop(); });
      if (document.hidden) api.start();
    }
  };
  window.PortfolioFavicon = api;
  api.animateWhenHidden();
})();
