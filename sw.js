// Ouvre le calendrier même si le réseau ou le serveur ne répond pas : dernière page reçue, polices et icône gardées sur l'appareil.
// Ne touche jamais aux données du calendrier (localStorage et IndexedDB).
const C='calendrier-page-1', PAGE=new URL('./',self.registration.scope).href;
const garder=async(k,r)=>{const c=await caches.open(C);await c.put(k,r)};
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(fetch(PAGE,{cache:'no-cache'}).then(r=>r.ok?garder(PAGE,r):0).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
  if(q.mode==='navigate'&&u.href.startsWith(PAGE)&&/^(index\.html)?$/.test(u.pathname.slice(new URL(PAGE).pathname.length))){
    const net=fetch(u.href,{cache:'no-cache'}).then(async r=>{if(r.ok&&!r.redirected)await garder(PAGE,r.clone()).catch(()=>{});return r});
    e.waitUntil(net.catch(()=>{}));
    e.respondWith((async()=>{const cop=await caches.match(PAGE).catch(()=>null);if(!cop)return net;
      const r=await Promise.race([net.catch(()=>null),new Promise(y=>setTimeout(()=>y(null),3500))]);return r&&r.ok?r:cop})());return}
  if(/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)||u.origin===location.origin&&/\/(icone\.png|manifest\.json)$/.test(u.pathname))
    e.respondWith((async()=>{const c=await caches.match(q).catch(()=>null);if(c)return c;const r=await fetch(q);if(r.ok||r.type==='opaque')e.waitUntil(garder(q,r.clone()).catch(()=>{}));return r})());
});
