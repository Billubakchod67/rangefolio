const cacheName = "rangefolio-tools-v4";
const shell = ["/tools/", "/beta.js","/app.js","/studio.js","/providers.js","/style.css","/atmosphere.css","/atmosphere.js","/locker.css","/experience.js","/design/icons.svg","/design/mark.svg","/design/space-grotesk.woff2"];
self.addEventListener("install", event => event.waitUntil(caches.open(cacheName).then(cache=>cache.addAll(shell))));
self.addEventListener("activate", event => event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith("rangefolio-tools-") && k!==cacheName).map(k=>caches.delete(k))))));
self.addEventListener("fetch",event=>{
  const url=new URL(event.request.url);
  if(event.request.method!=="GET" || url.origin!==location.origin || !shell.includes(url.pathname) || url.search) return;
  event.respondWith(fetch(event.request).then(async response=>{
    if(response.ok) {const cache=await caches.open(cacheName);await cache.put(event.request,response.clone());}
    return response;
  }).catch(()=>caches.match(event.request)));
});