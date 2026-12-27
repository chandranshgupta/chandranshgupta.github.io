/* Hinglish: build.py se generated deterministic service worker; sw.js khud precache me nahi hai */
const CACHE_NAME = "portfolio-aca52dcbefb6";
const PRECACHE = [
  "/",
  "/404.html",
  "/apple-touch-icon.png",
  "/assets/css/site.css",
  "/assets/js/404.js",
  "/assets/js/app.js",
  "/assets/js/favicon-animate.js",
  "/assets/js/favicon-clock.js",
  "/assets/js/gallery.js",
  "/assets/js/tab-title.js",
  "/assets/js/theme.js",
  "/favicon.ico",
  "/favicon.svg",
  "/fonts/archivo-latin.woff2",
  "/fonts/newsreader-latin.woff2",
  "/icon-192.png",
  "/icon-512.png",
  "/img/anvi.jpg",
  "/img/ashwamedha.jpg",
  "/img/bulk.jpg",
  "/img/datamind.jpg",
  "/img/dvr.jpg",
  "/img/malware.jpg",
  "/img/sarvadrishti.jpg",
  "/img/sensorlab.jpg",
  "/img/stealth.jpg",
  "/img/thadam.jpg",
  "/img/whatsapp.jpg",
  "/og-cover.jpg",
  "/projects/anvi/",
  "/projects/ashwamedha/",
  "/projects/bulk-website-ip-checker/",
  "/projects/datamind/",
  "/projects/dvr-forensics/",
  "/projects/sarvadrishti-emu/",
  "/projects/sarvadrishti/",
  "/projects/sensorlab/",
  "/projects/stealth-chat/",
  "/projects/thadam/",
  "/projects/whatsapp-automation-extension/",
  "/site.webmanifest"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE))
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
