// scripts/build.js troca o nome pelo commit: cada deploy instala um worker novo, que apaga
// os caches do anterior. Os dados (dados/<nome>.<hash>.*) têm o conteúdo no nome e ficam num
// cache à parte que atravessa deploys: quem volta só baixa o bloco que mudou.
const V = 'electra-dev';
const DADOS = 'electra-dados';
const PRECACHE = ['./', './index.html', './favicon.svg', './manifest.webmanifest'];

self.addEventListener('install', e => {
    self.skipWaiting();
    // cache: 'reload' passa por cima do cache HTTP (max-age=600 no GitHub Pages)
    e.waitUntil(caches.open(V).then(c => c.addAll(PRECACHE.map(u => new Request(u, { cache: 'reload' })))).catch(() => {}));
});

self.addEventListener('activate', e => {
    e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V && k !== DADOS).map(k => caches.delete(k)))));
    self.clients.claim();
});

const guarda = (e, req, res, nome = V) => e.waitUntil(caches.open(nome).then(c => c.put(req, res)).catch(() => {}));

self.addEventListener('fetch', e => {
    if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
    if (e.request.mode === 'navigate') {
        // página: rede primeiro (deploy aparece na hora), cache quando estiver sem rede
        e.respondWith(fetch(e.request.url, { cache: 'no-cache', credentials: 'same-origin', redirect: 'manual' })
            .then(r => { if (r.ok) guarda(e, e.request, r.clone()); return r; })
            .catch(() => caches.match(e.request).then(h => h || caches.match('./index.html'))));
        return;
    }
    const nome = new URL(e.request.url).pathname.includes('/dados/') ? DADOS : V;
    e.respondWith(caches.match(e.request).then(h => h || fetch(e.request).then(r => {
        if (r.ok) guarda(e, e.request, r.clone(), nome);
        return r;
    })));
});
