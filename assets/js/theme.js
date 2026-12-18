/*
 * Hinglish: Shared Day/Night theme loader aur toggle handler (index, project aur 404 pages ke liye).
 * Strict CSP ke saath kaam karta hai — localStorage se theme padh kar dataset.theme aur #theme sync karta hai.
 */
(function () {
  var btn = document.getElementById("theme") || document.getElementById("theme-404");

  function syncInk(dark) {
    // Hinglish: ASCII portrait canvas ke ink colors ko theme ke hisaab se update karo
    window.INK = dark ? "126,162,255" : "29,68,181";
    window.INK2 = dark ? "233,239,255" : "15,26,58";
  }

  function setTheme(t) {
    var dark = t === "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "";
    if (btn) {
      // Hinglish: label markup me hi hai (icon + .lbl), yahan textContent overwrite nahi karte
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
    }
    syncInk(dark);
    try {
      localStorage.setItem("theme", t);
    } catch (e) {}
  }

  var saved = null;
  try {
    saved = localStorage.getItem("theme");
  } catch (e) {}
  if (saved === "dark") {
    setTheme("dark");
  } else {
    syncInk(document.documentElement.dataset.theme === "dark");
    if (btn) {
      btn.setAttribute("aria-pressed", document.documentElement.dataset.theme === "dark" ? "true" : "false");
    }
  }

  if (btn) {
    btn.addEventListener("click", function () {
      setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
    });
  }

  // Hinglish: offline fallback ke liye same-origin service worker register karo
  if ("serviceWorker" in navigator && !window.__swReg) { window.__swReg = navigator.serviceWorker.register("/sw.js"); }
})();
