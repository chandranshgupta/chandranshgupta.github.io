/*
 * Hinglish: 404 blueprint radar, theme sync aur closest-route matcher.
 * Strict CSP ke saath kaam karta hai — koi innerHTML ya inline style nahi.
 */
(function () {
  var hero = document.getElementById("err-hero");
  var themeBtn = document.getElementById("theme-404");
  var pathEl = document.getElementById("err-path");
  var suggestEl = document.getElementById("err-suggest");
  var xyEl = document.getElementById("err-xy");
  var coordEl = document.getElementById("err-coord");
  var canvas = document.getElementById("err-radar");
  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Hinglish: static allowlisted routes taaki suggestion hamesha safe aur valid rahe
  var ROUTES = [
    { href: "/", label: "/ (Home)", keys: ["home", "index", "about", "portfolio"] },
    { href: "/#projects", label: "/#projects (All projects)", keys: ["project", "projects", "work"] },
    { href: "/#timeline", label: "/#timeline (Timeline)", keys: ["timeline", "experience", "resume", "cv"] },
    { href: "/#toolkit", label: "/#toolkit (Toolkit)", keys: ["toolkit", "skills", "stack", "tools"] },
    { href: "/#contact", label: "/#contact (Contact)", keys: ["contact", "email", "linkedin", "github"] },
    { href: "/llms.txt", label: "/llms.txt", keys: ["llms.txt", "llm.txt", "llms", "llm"] },
    { href: "/llms-full.txt", label: "/llms-full.txt", keys: ["llms-full.txt", "llms-full"] },
    { href: "/index.md", label: "/index.md", keys: ["index.md", "markdown"] },
    { href: "/sitemap.xml", label: "/sitemap.xml", keys: ["sitemap.xml", "sitemap"] },
    { href: "/robots.txt", label: "/robots.txt", keys: ["robots.txt", "robots"] },
    { href: "/projects/sarvadrishti/", label: "/projects/sarvadrishti/", keys: ["sarvadrishti", "rustama", "emulator", "android"] },
    { href: "/projects/sensorlab/", label: "/projects/sensorlab/", keys: ["sensorlab", "arduino", "uno", "sensors"] },
    { href: "/projects/anvi/", label: "/projects/anvi/", keys: ["anvi", "security", "audit"] },
    { href: "/projects/android-malware-analysis/", label: "/projects/android-malware-analysis/", keys: ["malware", "apk", "analysis"] },
    { href: "/projects/bulk-message-classifier/", label: "/projects/bulk-message-classifier/", keys: ["bulk", "classifier", "spam"] },
    { href: "/projects/dvr-forensics/", label: "/projects/dvr-forensics/", keys: ["dvr", "forensics", "video"] },
    { href: "/projects/datamind/", label: "/projects/datamind/", keys: ["datamind", "data", "rag"] },
    { href: "/projects/stealth-cipher/", label: "/projects/stealth-cipher/", keys: ["stealth", "cipher", "crypto"] },
    { href: "/projects/whatsapp-osint/", label: "/projects/whatsapp-osint/", keys: ["whatsapp", "osint"] }
  ];

  // Hinglish: Day/Night theme localStorage se sync karo aur toggle bind karo
  function setTheme(t) {
    var dark = t === "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "";
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", dark ? "true" : "false");
      themeBtn.textContent = dark ? "Day" : "Night";
    }
    try {
      localStorage.setItem("theme", t);
    } catch (err) {
      console.warn("Theme persistence unavailable:", err);
    }
  }

  var saved = null;
  try {
    saved = localStorage.getItem("theme");
  } catch (err) {
    console.warn("Theme read unavailable:", err);
  }
  if (saved === "dark") setTheme("dark");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
    });
  }

  // Hinglish: requested path ko safely textContent se dikhao aur closest route nikalo
  var rawPath = window.location.pathname || "/";
  if (pathEl) pathEl.textContent = rawPath;

  function editDist(a, b) {
    // Hinglish: chhota Levenshtein distance taaki typos (jaise /llm.txt, /robot.txt) sahi match karein
    var m = a.length, n = b.length, dp = [];
    for (var i = 0; i <= m; i++) { dp[i] = [i]; }
    for (var j = 0; j <= n; j++) { dp[0][j] = j; }
    for (var i2 = 1; i2 <= m; i2++) {
      for (var j2 = 1; j2 <= n; j2++) {
        var cost = a[i2 - 1] === b[j2 - 1] ? 0 : 1;
        dp[i2][j2] = Math.min(dp[i2 - 1][j2] + 1, dp[i2][j2 - 1] + 1, dp[i2 - 1][j2 - 1] + cost);
      }
    }
    return dp[m][n];
  }

  function scoreRoute(pathLower, route) {
    var clean = pathLower.replace(/^\/+|\/+$/g, "");
    if (!clean) return 0;
    var last = clean.split("/").pop() || clean;
    var best = 0;
    for (var i = 0; i < route.keys.length; i++) {
      var k = route.keys[i], pts = 0;
      if (last === k) pts = 40 + k.length;
      else if (last.indexOf(k) !== -1) pts = 20 + k.length;
      else if (k.indexOf(last) !== -1 && last.length >= 2) pts = 15 + last.length;
      else if (clean.indexOf(k) !== -1) pts = 5 + k.length;
      if (pts > best) best = pts;
    }
    var hrefClean = route.href.toLowerCase().replace(/^\/+|\/+$/g, "");
    var d = editDist(clean, hrefClean);
    var sim = Math.max(0, 12 - d * 2);
    return best + sim;
  }

  if (suggestEl) {
    var lower = rawPath.toLowerCase();
    var top = ROUTES[0], topScore = 0;
    for (var r = 0; r < ROUTES.length; r++) {
      var s = scoreRoute(lower, ROUTES[r]);
      if (s > topScore) { topScore = s; top = ROUTES[r]; }
    }
    suggestEl.setAttribute("href", top.href);
    suggestEl.textContent = top.label;
  }

  // Hinglish: radar canvas + cursor tracking; mouse move pe blueprint coordinates update hote hain
  var mx = 0.5, my = 0.5, active = false, angle = 0;
  var blips = [
    { a: 0.9, r: 0.42 },
    { a: 2.4, r: 0.68 },
    { a: 4.1, r: 0.55 },
    { a: 5.3, r: 0.78 }
  ];

  function pad3(n) {
    var s = String(Math.max(0, Math.min(999, Math.round(n))));
    while (s.length < 3) s = "0" + s;
    return s;
  }

  if (hero) {
    hero.addEventListener("pointermove", function (ev) {
      var rect = hero.getBoundingClientRect();
      var px = ev.clientX - rect.left;
      var py = ev.clientY - rect.top;
      hero.style.setProperty("--mx", px + "px");
      hero.style.setProperty("--my", py + "px");
      hero.classList.add("live");
      mx = Math.max(0, Math.min(1, px / Math.max(1, rect.width)));
      my = Math.max(0, Math.min(1, py / Math.max(1, rect.height)));
      active = true;
      var mark = hero.querySelector(".ruler .mark");
      if (mark) mark.style.left = Math.round(mx * 100) + "%";
      var label = "X " + pad3(px) + " · Y " + pad3(py);
      if (coordEl) coordEl.textContent = label;
      if (xyEl) xyEl.textContent = label + " (locked)";
    });
    hero.addEventListener("pointerleave", function () {
      active = false;
      hero.classList.remove("live");
      if (xyEl) xyEl.textContent = "Move cursor to scan grid";
    });
  }

  function cssVar(name, fallback) {
    var v = getComputedStyle(document.documentElement).getPropertyValue(name);
    return v ? v.trim() : fallback;
  }

  function drawRadar() {
    if (!canvas) return;
    var ctx = canvas.getContext("2d");
    var w = canvas.width, h = canvas.height, cx = w / 2, cy = h / 2, rad = w * 0.44;
    var blue = cssVar("--blue", "#1d44b5");
    var marker = cssVar("--marker", "#f0b429");
    var rule = cssVar("--rule", "#cbd7ee");

    ctx.clearRect(0, 0, w, h);

    // Hinglish: outer blueprint circles aur crosshair axes
    ctx.strokeStyle = rule;
    ctx.lineWidth = 1.25;
    for (var i = 1; i <= 4; i++) {
      ctx.beginPath();
      ctx.arc(cx, cy, (rad * i) / 4, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.moveTo(cx - rad - 10, cy); ctx.lineTo(cx + rad + 10, cy);
    ctx.moveTo(cx, cy - rad - 10); ctx.lineTo(cx, cy + rad + 10);
    ctx.stroke();

    // Hinglish: rotating sweep wedge
    var endA = angle;
    var startA = angle - 0.55;
    ctx.fillStyle = blue;
    ctx.globalAlpha = 0.14;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, rad, startA, endA);
    ctx.closePath();
    ctx.fill();

    ctx.globalAlpha = 0.85;
    ctx.strokeStyle = blue;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(endA) * rad, cy + Math.sin(endA) * rad);
    ctx.stroke();

    // Hinglish: unmapped sector blips
    for (var b = 0; b < blips.length; b++) {
      var bx = cx + Math.cos(blips[b].a) * rad * blips[b].r;
      var by = cy + Math.sin(blips[b].a) * rad * blips[b].r;
      var diff = ((endA - blips[b].a) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
      var glow = diff < 1.2 ? 1 - diff / 1.2 : 0.2;
      ctx.globalAlpha = glow;
      ctx.fillStyle = b === 0 ? marker : blue;
      ctx.beginPath();
      ctx.arc(bx, by, b === 0 ? 4.5 : 3, 0, Math.PI * 2);
      ctx.fill();
    }

    // Hinglish: cursor-locked amber reticle
    if (active) {
      var tx = cx + (mx - 0.5) * rad * 1.6;
      var ty = cy + (my - 0.5) * rad * 1.6;
      ctx.globalAlpha = 0.95;
      ctx.strokeStyle = marker;
      ctx.lineWidth = 1.75;
      ctx.strokeRect(tx - 8, ty - 8, 16, 16);
      ctx.beginPath();
      ctx.arc(tx, ty, 2.5, 0, Math.PI * 2);
      ctx.fillStyle = marker;
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    if (!reduced) {
      angle = (angle + 0.025) % (Math.PI * 2);
      requestAnimationFrame(drawRadar);
    }
  }

  drawRadar();
})();
