const CACHE = "black-case-v16";
const SHELL = [
  "./",
  "./index.html",
  "./styles.css",
  "./game-core.js",
  "./game.js",
  "./icons/favicon-48.png",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png",
  "./manifest.webmanifest",
  "./art/manual/mobile.webp",
  "./art/manual/move.webp",
  "./art/manual/optimize.webp",
  "./art/manual/rotate.webp",
  "./art/manual/save.webp",
  "./art/manual/score.webp",
  "./art/manual/transfer.webp",
  "./art/manual/validate.webp",
  "./art/textures/concrete.webp",
  "./art/textures/foam.webp",
  "./art/textures/grain.webp",
  "./art/textures/shell.webp",
  "./art/textures/steel.webp",
  "./art/ui/attach.webp",
  "./art/ui/autosort.webp",
  "./art/ui/close.webp",
  "./art/ui/contracts.webp",
  "./art/ui/fullscreen.webp",
  "./art/ui/heal.webp",
  "./art/ui/help.webp",
  "./art/ui/load.webp",
  "./art/ui/mute.webp",
  "./art/ui/reset.webp",
  "./art/ui/rotate.webp",
  "./art/ui/scan.webp",
  "./art/ui/sound.webp",
  "./art/ui/transfer.webp",
  "./art/ui/undo.webp",
  "./art/ui/validate.webp",
  "./art/emblem.webp",
  "./art/keyart.webp",
  "./art/seal.webp",
  "./art/contracts/protocol-01.webp",
  "./art/contracts/protocol-02.webp",
  "./art/contracts/protocol-03.webp",
  "./art/contracts/protocol-04.webp",
  "./art/contracts/protocol-05.webp",
  "./art/contracts/protocol-06.webp",
  "./art/contracts/protocol-07.webp",
  "./art/contracts/protocol-08.webp",
  "./art/contracts/protocol-09.webp",
  "./art/contracts/protocol-10.webp",
  "./art/contracts/protocol-11.webp",
  "./art/contracts/protocol-12.webp",
  "./art/contracts/protocol-13.webp",
  "./art/contracts/random.webp",
  "./art/contracts/sandbox.webp",
  "./sprites/ammo.webp",
  "./sprites/ammo556.webp",
  "./sprites/ammo57.webp",
  "./sprites/ammoLong.webp",
  "./sprites/antenna.webp",
  "./sprites/armor.webp",
  "./sprites/battery.webp",
  "./sprites/carbine.webp",
  "./sprites/carbineKitted.webp",
  "./sprites/catalyst.webp",
  "./sprites/combatShotgun.webp",
  "./sprites/coolant.webp",
  "./sprites/extMag.webp",
  "./sprites/flash.webp",
  "./sprites/foregrip.webp",
  "./sprites/grenade.webp",
  "./sprites/herb.webp",
  "./sprites/holo.webp",
  "./sprites/keycard.webp",
  "./sprites/knife.webp",
  "./sprites/laser.webp",
  "./sprites/magnum.webp",
  "./sprites/magnumAmmo.webp",
  "./sprites/marksman.webp",
  "./sprites/marksmanScoped.webp",
  "./sprites/mine.webp",
  "./sprites/mixedHerb.webp",
  "./sprites/pdw.webp",
  "./sprites/pistol.webp",
  "./sprites/powerCell.webp",
  "./sprites/radio.webp",
  "./sprites/ration.webp",
  "./sprites/relic.webp",
  "./sprites/rifle.webp",
  "./sprites/rifleScoped.webp",
  "./sprites/sample.webp",
  "./sprites/scope.webp",
  "./sprites/scope4.webp",
  "./sprites/shells.webp",
  "./sprites/shotgun.webp",
  "./sprites/smg.webp",
  "./sprites/spray.webp",
  "./sprites/straps.webp",
  "./sprites/suppressor.webp",
  "./sprites/toolkit.webp",
  "./sprites/tubeExt.webp",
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
