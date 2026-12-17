// A background tab slows page timers to about one tick a second. A Web Worker's timer is not slowed,
// so favicon-animate.js asks this worker to tick, and the favicon keeps moving.
var timer = null;
onmessage = function (e) {
  clearInterval(timer);
  if (e.data > 0) timer = setInterval(function () { postMessage(0); }, e.data);
};
