/* Hinglish: build.py se generated deterministic service worker; sw.js khud precache me nahi hai */
const CACHE_NAME = "portfolio-eba09efa7d46";
const PRECACHE = [
  "/",
  "/404.html",
  "/apple-touch-icon.png",
  "/assets/css/site.css?v=72d0270b",
  "/assets/js/404.js?v=d417f22b",
  "/assets/js/app.js?v=ff69413f",
  "/assets/js/favicon-animate.js?v=1833cdf4",
  "/assets/js/favicon-clock.js?v=f9a5af8f",
  "/assets/js/gallery.js?v=0d5a14ae",
  "/assets/js/tab-title.js?v=2385f8f3",
  "/assets/js/theme.js?v=b926626e",
  "/favicon.ico",
  "/favicon.svg",
  "/fonts/archivo-latin.woff2",
  "/fonts/newsreader-latin.woff2",
  "/icon-192.png",
  "/icon-512.png",
  "/img/anvi.jpg",
  "/img/bulk.jpg",
  "/img/datamind.jpg",
  "/img/dvr.jpg",
  "/img/malware.jpg",
  "/img/sarvadrishti.jpg",
  "/img/sensorlab.jpg",
  "/img/stealth.jpg",
  "/img/whatsapp.jpg",
  "/og-cover.jpg",
  "/projects/anvi/",
  "/projects/bulk-website-ip-checker/",
  "/projects/datamind/",
  "/projects/dvr-forensics/",
  "/projects/sarvadrishti-emu/",
  "/projects/sarvadrishti/",
  "/projects/sensorlab/",
  "/projects/stealth-chat/",
  "/projects/whatsapp-automation-extension/",
  "/site.webmanifest"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE.map((u) => new Request(u, { cache: "reload" }))))
  );
});

self.addEventListener("activate", (event) => {
  // Hinglish: clients.claim() se pehli visit par bhi page worker ke control me aa jaata hai (offline ke liye zaroori)
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Hinglish: HTML navigation requests network-first aur cache fallback; sirf res.ok cache karein
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || caches.match("/")))
    );
    return;
  }

  // Hinglish: fonts, CSS, JS, images aur icons ke liye cache-first strategy
  event.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then((c) => c.put(req, copy));
        }
        return res;
      });
    })
  );
});
