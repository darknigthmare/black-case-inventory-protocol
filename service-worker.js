const CACHE = "black-case-v10";
const SHELL = [
  "./",
  "./index.html",
  "./styles.css",
  "./game-core.js",
  "./game.js",
  "./art/keyart.webp",
  "./icons/favicon-48.png",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png",
  "./manifest.webmanifest",
  "./sprites/ammo.webp",
  "./sprites/ammoLong.webp",
  "./sprites/antenna.webp",
  "./sprites/armor.webp",
  "./sprites/battery.webp",
  "./sprites/catalyst.webp",
  "./sprites/coolant.webp",
  "./sprites/flash.webp",
  "./sprites/grenade.webp",
  "./sprites/herb.webp",
  "./sprites/keycard.webp",
  "./sprites/knife.webp",
  "./sprites/magnum.webp",
  "./sprites/magnumAmmo.webp",
  "./sprites/mine.webp",
  "./sprites/mixedHerb.webp",
  "./sprites/pistol.webp",
  "./sprites/powerCell.webp",
  "./sprites/radio.webp",
  "./sprites/ration.webp",
  "./sprites/relic.webp",
  "./sprites/rifle.webp",
  "./sprites/rifleScoped.webp",
  "./sprites/sample.webp",
  "./sprites/scope.webp",
  "./sprites/shells.webp",
  "./sprites/shotgun.webp",
  "./sprites/smg.webp",
  "./sprites/spray.webp",
  "./sprites/straps.webp",
  "./sprites/toolkit.webp",
];

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("message", event => {
  if (event.data === "SKIP_WAITING") self.skipWaiting();
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request)
        .then(response => {
          if (response.ok) {
            const copy = response.clone();
            event.waitUntil(caches.open(CACHE).then(cache => cache.put("./index.html", copy)));
          }
          return response;
        })
        .catch(async () => (await caches.match("./index.html")) || caches.match("./")),
    );
    return;
  }

  event.respondWith((async () => {
    const cached = await caches.match(request);
    const refresh = fetch(request).then(response => {
      if (response.ok) {
        const copy = response.clone();
        event.waitUntil(caches.open(CACHE).then(cache => cache.put(request, copy)));
      }
      return response;
    });
    if (cached) {
      event.waitUntil(refresh.catch(() => undefined));
      return cached;
    }
    return refresh;
  })());
});
