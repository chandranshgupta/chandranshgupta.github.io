/*
 * Animated tab title: only while the visitor is on ANOTHER tab.
 *
 * Browsers cut a tab title after about 20 characters, so each message is short and the useful
 * words come first. While hidden it types each message in, holds it, then moves to the next.
 * Back on the page the real <title> returns. The title in the served HTML is never changed,
 * so search engines always see the proper one.
 *
 * Hidden tabs slow ordinary page timers a lot, so the ticks come from a Web Worker (the same
 * small clock the favicon uses), and what to show is computed from elapsed time, not from a
 * count of ticks. If the worker cannot start, a slow timer still shows the right text.
 * With prefers-reduced-motion it swaps whole messages slowly instead of typing.
 */
(function () {
  var dataEl = document.getElementById('data');
  var messages = [];
  try { messages = (JSON.parse(dataEl.textContent).title_messages) || []; } catch (e) { /* no messages: do nothing */ }
  if (!messages.length) return;

  var original = document.title;
  var TYPE_MS = 70, HOLD_MS = 1800, SWAP_MS = 4000, TICK_MS = 100;
  var CLOCK_URL = document.currentScript ? document.currentScript.src.replace('tab-title.js', 'favicon-clock.js') : '';
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var running = false, startedAt = 0, worker = null, timer = null;

  // What the title should read after `ms` milliseconds of being hidden.
  function titleAt(ms) {
    if (reduced) return messages[Math.floor(ms / SWAP_MS) % messages.length];
    var cycle = messages.map(function (m) { return m.length * TYPE_MS + HOLD_MS; });
    var total = cycle.reduce(function (a, b) { return a + b; }, 0);
    var t = ms % total, i = 0;
    while (t >= cycle[i]) { t -= cycle[i]; i++; }
    return messages[i].slice(0, Math.max(1, Math.min(messages[i].length, Math.floor(t / TYPE_MS) + 1)));
  }

  function tick() { if (running) document.title = titleAt(performance.now() - startedAt); }

  function startClock() {
    if (window.Worker && CLOCK_URL) {
      try { worker = new Worker(CLOCK_URL); worker.onmessage = tick; worker.onerror = slowTimer; worker.postMessage(TICK_MS); return; }
      catch (e) { /* fall through */ }
    }
    slowTimer();
  }
  function slowTimer() { if (worker) { worker.terminate(); worker = null; } if (!timer) timer = setInterval(tick, 1000); }

  function start() { if (running) return; running = true; startedAt = performance.now(); tick(); startClock(); }
  function stop() {
    if (!running) return;
    running = false;
    if (worker) { worker.terminate(); worker = null; }
    if (timer) { clearInterval(timer); timer = null; }
    document.title = original;
  }

  window.PortfolioTitle = { start: start, stop: stop, titleAt: titleAt };
  document.addEventListener('visibilitychange', function () { if (document.hidden) start(); else stop(); });
  if (document.hidden) start();
})();
