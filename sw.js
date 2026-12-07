// «مبين» moved to /mobin.app/. A phone that kept the old app offline asks for this file to update it: this worker
// removes the old address's saved files, steps aside, and sends open windows to the new address.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const name of await caches.keys()) {
    const c = await caches.open(name);
    for (const req of await c.keys()) if (new URL(req.url).pathname.startsWith("/iqra-quran-app/")) await c.delete(req);
  }
  await self.registration.unregister();
  for (const w of await self.clients.matchAll({ type: "window" })) if (!w.url.includes("/move.html")) w.navigate(w.url.replace("/iqra-quran-app/", "/mobin.app/")).catch(() => {});
})()));
