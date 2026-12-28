// Static allowlist only. Never intercept weather, the demo, map searches or position.
const VERSION = "dca-weather-c1";
const paths = [
  "./",
  "index.html",
  "mark.svg",
  "map.mjs",
  "core.mjs",
  "words.mjs",
  "map.css",
  "monthly.json",
  "land.geojson",
  "MYS.geojson",
  "BGD.geojson",
  "vendor/leaflet.css",
  "vendor/leaflet.js",
  "CREDITS.txt",
];
const publicFiles = paths.map((p) => new URL(p, self.registration.scope).href);
self.addEventListener("install", (e) =>
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(publicFiles))),
);
self.addEventListener("activate", (e) =>
  e.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k.startsWith("dca-weather-") && k !== VERSION)
            .map((k) => caches.delete(k)),
        ),
      ),
  ),
);
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || !publicFiles.includes(e.request.url))
    return;
  e.respondWith(
    caches
      .open(VERSION)
      .then(async (c) => (await c.match(e.request.url)) || fetch(e.request)),
  );
});
