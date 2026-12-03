/* APOTEK SMART POS Service Worker — Cache First for static app shell assets. */
const SW_VERSION='apotek-shell-v8-stage12-st12-03';
const SHELL_CACHE=SW_VERSION+'-shell';
const STATIC_CACHE=SW_VERSION+'-static';
const SHELL_URLS=['./','./index.html','./manifest.webmanifest','./pwa-config.js','./api-bridge.js','./icons/icon-192.png','./icons/icon-512.png'];
self.addEventListener('install',event=>{event.waitUntil((async()=>{const c=await caches.open(SHELL_CACHE);await c.addAll(SHELL_URLS);await self.skipWaiting();})());});
self.addEventListener('activate',event=>{event.waitUntil((async()=>{const keys=await caches.keys();await Promise.all(keys.filter(k=>k.startsWith('apotek-shell-')&&k!==SHELL_CACHE).map(k=>caches.delete(k)));await self.clients.claim();})());});
self.addEventListener('fetch',event=>{const req=event.request;if(req.method!=='GET')return;const url=new URL(req.url);if(url.origin!==self.location.origin)return;
  // Only cache same-origin static assets. Do not intercept API calls, GAS endpoints, or dynamic query routes.
  if(req.mode==='navigate'){event.respondWith((async()=>{try{const fresh=await fetch(req);if(fresh.ok){const c=await caches.open(SHELL_CACHE);c.put('./index.html',fresh.clone());}return fresh;}catch(_){return (await caches.match('./index.html'))||Response.error();}})());return;}
  const isStatic=/\.(?:js|css|html|webmanifest|svg|png|jpg|jpeg|woff2?)$/i.test(url.pathname);if(!isStatic)return;
  event.respondWith((async()=>{const cached=await caches.match(req);if(cached)return cached;try{const response=await fetch(req);if(response.ok){const c=await caches.open(STATIC_CACHE);c.put(req,response.clone());}return response;}catch(_){return Response.error();}})());
});
