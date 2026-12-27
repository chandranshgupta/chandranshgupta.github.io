/* Hinglish: project page ke screenshots ko bade dialog me dikhata hai; JS na ho to link seedha image kholta hai */
(function () {
  var shots = Array.prototype.slice.call(document.querySelectorAll("a.shot"));
  if (!shots.length || !window.HTMLDialogElement) return;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  var box = el("dialog", "lightbox");
  var img = el("img");
  var cap = el("p");
  var bar = el("div", "lb-bar");
  var prev = el("button", "", "Previous");
  var next = el("button", "", "Next");
  var close = el("button", "", "Close");
  [prev, next, close].forEach(function (b) { b.type = "button"; bar.appendChild(b); });
  box.setAttribute("aria-label", "Screenshot viewer");
  box.appendChild(img);
  box.appendChild(cap);
  box.appendChild(bar);
  document.body.appendChild(box);

  var at = 0;
  function show(i) {
    at = (i + shots.length) % shots.length;
    var thumb = shots[at].querySelector("img");
    img.src = shots[at].getAttribute("href");
    img.alt = thumb.alt;
    cap.textContent = (at + 1) + " of " + shots.length + ". " + thumb.alt;
  }

  shots.forEach(function (a, i) {
    a.addEventListener("click", function (ev) {
      if (ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
      ev.preventDefault();
      show(i);
      box.showModal();
    });
  });
  prev.addEventListener("click", function () { show(at - 1); });
  next.addEventListener("click", function () { show(at + 1); });
  close.addEventListener("click", function () { box.close(); });
  box.addEventListener("click", function (ev) { if (ev.target === box) box.close(); });
  box.addEventListener("keydown", function (ev) {
    if (ev.key === "ArrowLeft") show(at - 1);
    if (ev.key === "ArrowRight") show(at + 1);
  });
})();
