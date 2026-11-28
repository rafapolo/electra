  /* ---------- tour (?tour=1 ou botão ▶) ----------
     Roteiro em design/tour.json (números conferidos em design/tour.md: só as câmeras mudam).
     Faixas de cinema em cima e embaixo, legenda na de baixo, câmera que voa e depois deriva
     devagar. Esc sai e devolve camadas, fontes, painel e câmera como estavam.
     ?rapido=N divide o relógio por N (teste); window.tourCena(i) põe a cena i parada. */
  const ROTEIRO = JSON.parse(document.getElementById('roteiro').textContent).cenas;
  const RAPIDO = Math.max(1, +((location.search.match(/[?&]rapido=(\d+)/) || [])[1] || 1));
  const TOUR = { on: false, i: 0, pausa: false, ini: 0, dur: 0, resta: 0, timer: null, salvo: null, lugar: null, deriva: null };
  // o tempo de cada cena sai da frase: 1,5 s + 65 ms por caractere, entre 7 e 16 s
  const durDe = c => (Math.min(16000, Math.max(7000, 1500 + 65 * (L === 'en' ? c.frase_en : c.frase).length)) + (c.extra_ms || 0)) / RAPIDO;
  const elT = id => document.getElementById(id);

  function barra() { return elT('tour').querySelector('.faixa.cima').offsetHeight; }
  function folgaTour(c) {
    const cima = barra(), baixo = elT('tour').querySelector('.faixa.baixo').offsetHeight;
    const lateral = c.painel && !CELULAR.matches ? Math.min(780, innerWidth * 0.58) : 0;
    const p = { top: cima + 16, bottom: baixo + 16, left: 24, right: 24 + lateral };
    if (c.painel && CELULAR.matches) p.bottom += innerHeight * 0.4;
    return p;
  }
  // os zooms do roteiro são de 1280 × 800: tela menor desconta
  const ajusteZoom = () => Math.min(0, Math.log2(Math.min(innerWidth / 1280, innerHeight / 800)));

  function poeCamadas(c) {
    for (const [nome, on] of Object.entries(c.camadas || {})) {
      const cb = document.querySelector(`[data-camada="${nome}"]`);
      if (cb && cb.checked !== on) { cb.checked = on; cb.dispatchEvent(new Event('change')); }
    }
    ligadas.clear();
    (c.fontes ? c.fontes.map(cod => CLASSES.findIndex(x => x[0] === cod)).filter(i => i >= 0) : CLASSES.map((_, i) => i)).forEach(i => ligadas.add(i));
    map.setFilter('usinas', ['in', ['get', 'c'], ['literal', [...ligadas]]]);
    montaFontes();
  }
  function realceDe(c) {
    if (!c.realce) return null;
    if (c.realce.tipo === 'usina') { const i = U.ceg.indexOf(c.realce.ceg); return i < 0 ? null : geomDe('usina', i); }
    const i = LT.findIndex(l => l.n === c.realce.nome); return i < 0 ? null : geomDe('lt', i);
  }
  function poeLugar(c) {
    if (TOUR.lugar) { TOUR.lugar.remove(); TOUR.lugar = null; }
    if (!c.lugar) return;
    const el = document.createElement('div');
    el.className = 'tour-lugar';
    el.innerHTML = `<i></i><span>${esc(c.lugar.nome)}</span>`;
    TOUR.lugar = new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat([c.lugar.lon, c.lugar.lat]).addTo(map);
  }
  async function poePainel(c) {
    if (c.painel && c.painel.sistema) {
      subSel = c.painel.sub || 'SIN'; janSel = c.painel.janela || 10;
      await sistema(true);
      // foco: rola o painel até o gráfico de que a frase fala (figure[data-g])
      const alvo = c.painel.foco && document.querySelector(`#graficos figure[data-g="${c.painel.foco}"]`);
      if (alvo) alvo.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    } else if ($('#sistema').classList.contains('aberto')) {
      $('#sistema').classList.remove('aberto'); $('#btSistema').setAttribute('aria-expanded', false);
    }
  }
  function voa(c, dur) {
    const z = ajusteZoom(), padding = folgaTour(c);
    let cam;
    const g = realceDe(c);
    if (c.camera.fit === 'realce' && g) {
      const pts = (g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : [[g.coordinates]]).flat();
      const b = pts.reduce((b, p) => b.extend(p), new maplibregl.LngLatBounds(pts[0], pts[0]));
      const cf = map.cameraForBounds(b, { padding, bearing: c.camera.bearing || 0 });
      cam = { center: cf.center, zoom: cf.zoom - 0.15 };
    } else cam = { center: c.camera.center, zoom: c.camera.zoom + z };
    const voo = Math.min(3600, dur * 0.35);
    const op = { ...cam, pitch: c.camera.pitch || 0, bearing: c.camera.bearing || 0, duration: voo, essential: true, curve: 1.3 };
    if (!c.camera.fit) op.padding = padding;
    map.flyTo(op);
    Som.voo(voo);
    TOUR.deriva = c.deriva ? { zoom: cam.zoom + (c.deriva.zoom || 0), bearing: (c.camera.bearing || 0) + (c.deriva.bearing || 0) } : null;
    map.once('moveend', () => { if (TOUR.on && !TOUR.pausa) deriva(); });
  }
  function deriva() {
    if (!TOUR.deriva) return;
    const resta = Math.max(500, TOUR.dur - (performance.now() - TOUR.ini));
    map.easeTo({ zoom: TOUR.deriva.zoom, bearing: TOUR.deriva.bearing, duration: resta, easing: x => x, essential: true });
  }

  function legenda(c) {
    const k = elT('tour-kicker'), f = elT('tour-frase');
    elT('tour-texto').classList.remove('visivel');
    setTimeout(() => {
      k.textContent = L === 'en' ? c.kicker_en : c.kicker;
      f.textContent = L === 'en' ? c.frase_en : c.frase;
      elT('tour-texto').classList.add('visivel');
    }, 250 / RAPIDO);

  }
  /* uma barra só para o tour inteiro: o começo de cada cena é a soma das anteriores */
  const total = () => ROTEIRO.reduce((a, c) => a + durDe(c), 0);
  const inicioDe = i => ROTEIRO.slice(0, i).reduce((a, c) => a + durDe(c), 0);
  const relogio = ms => { const s = Math.round(ms / 1000 * RAPIDO); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
  function marcasBarra() {
    const T = total();
    elT('tour-marcas').innerHTML = ROTEIRO.slice(1).map((_, j) => `<i style="left:${100 * inicioDe(j + 1) / T}%"></i>`).join('');
    elT('tour-tempo-total').textContent = relogio(T);
  }
  function progresso(dur, de = 0) {
    const T = total(), a = inicioDe(TOUR.i) + dur * de, z = inicioDe(TOUR.i) + dur;
    const b = elT('tour-prog');
    b.style.transition = 'none'; b.style.width = (100 * a / T) + '%';
    void b.offsetWidth;
    b.style.transition = `width ${z - a}ms linear`; b.style.width = (100 * z / T) + '%';
    clearInterval(TOUR.relogio);
    const t0 = performance.now();
    const marca = () => { elT('tour-tempo').textContent = relogio(Math.min(z, a + performance.now() - t0)); };
    marca(); TOUR.relogio = setInterval(marca, 250);
  }

  async function cena(i) {
    clearTimeout(TOUR.timer);
    TOUR.i = Math.max(0, Math.min(ROTEIRO.length - 1, i));
    const c = ROTEIRO[TOUR.i];
    TOUR.dur = durDe(c); TOUR.ini = performance.now(); TOUR.pausa = false;
    elT('tour-pausa').textContent = '❚❚'; elT('tour-pausa').setAttribute('aria-label', t('tourPausa'));
    legenda(c);
    progresso(TOUR.dur);
    Som.cena(c.id);
    poeCamadas(c);
    map.setPaintProperty('gd', 'circle-radius', raioMW(0.9, c.gd === 'ci' ? 'mwci' : 'mw'));
    marca(realceDe(c));
    poeLugar(c);
    await poePainel(c);
    voa(c, TOUR.dur);
    TOUR.timer = setTimeout(proxima, TOUR.dur);
  }
  function proxima() { if (TOUR.i >= ROTEIRO.length - 1) sairTour(); else cena(TOUR.i + 1); }
  function anterior() {
    // ← no começo da cena volta uma; depois de 2 s recomeça a mesma
    cena(performance.now() - TOUR.ini > 2000 / RAPIDO ? TOUR.i : TOUR.i - 1);
  }
  function pausa() {
    if (!TOUR.on) return;
    if (!TOUR.pausa) {
      TOUR.pausa = true; clearTimeout(TOUR.timer); map.stop();
      TOUR.resta = TOUR.dur - (performance.now() - TOUR.ini);
      const b = elT('tour-prog'); b.style.width = getComputedStyle(b).width; b.style.transition = 'none'; clearInterval(TOUR.relogio);
      Som.pausa(true);
      elT('tour-pausa').textContent = '▶'; elT('tour-pausa').setAttribute('aria-label', t('tourRetoma'));
    } else {
      TOUR.pausa = false;
      TOUR.ini = performance.now() - (TOUR.dur - TOUR.resta);
      progresso(TOUR.dur, 1 - TOUR.resta / TOUR.dur);
      deriva(); Som.pausa(false);
      TOUR.timer = setTimeout(proxima, TOUR.resta);
      elT('tour-pausa').textContent = '❚❚'; elT('tour-pausa').setAttribute('aria-label', t('tourPausa'));
    }
  }

  async function entraTour() {
    if (TOUR.on) return;
    await precisaGd(); await precisaSin();
    TOUR.salvo = {
      cam: { center: map.getCenter(), zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing() },
      camadas: Object.fromEntries([...document.querySelectorAll('[data-camada]')].map(cb => [cb.dataset.camada, cb.checked])),
      ligadas: [...ligadas], sistema: $('#sistema').classList.contains('aberto'), subSel, janSel, atual,
    };
    TOUR.on = true;
    fecha();
    Som.entra(); marcasBarra(); medeProximidade(); maos(false);
    document.body.classList.add('em-tour');
    elT('tour').hidden = false;
    // realce de cinema: o traçado escolhido em âmbar e grosso
    map.setPaintProperty('sel-lt', 'line-color', '#f5b301'); map.setPaintProperty('sel-lt', 'line-width', 5); map.setPaintProperty('sel-lt', 'line-opacity', 0.95);
    map.setPaintProperty('sel', 'circle-stroke-color', '#f5b301');
    // círculos deitados no chão: com a câmera inclinada, a perspectiva aparece
    map.setPaintProperty('usinas', 'circle-radius', raioMW(0.75));   // em tela de cinema, ponto maior
    requestAnimationFrame(() => { elT('tour').classList.add('aberto'); setTimeout(() => cena(0), 450 / RAPIDO); });
    elT('tour-sair').focus({ preventScroll: true });
  }
  function sairTour() {
    if (!TOUR.on) return;
    TOUR.on = false; clearTimeout(TOUR.timer); clearInterval(TOUR.relogio); map.stop();
    Som.sai(); maos(true);
    if (TOUR.lugar) { TOUR.lugar.remove(); TOUR.lugar = null; }
    const s = TOUR.salvo;
    elT('tour').classList.remove('aberto');
    document.body.classList.remove('em-tour');
    setTimeout(() => { elT('tour').hidden = true; }, 400);
    for (const [nome, on] of Object.entries(s.camadas)) {
      const cb = document.querySelector(`[data-camada="${nome}"]`);
      if (cb.checked !== on) { cb.checked = on; cb.dispatchEvent(new Event('change')); }
    }
    ligadas.clear(); s.ligadas.forEach(i => ligadas.add(i));
    map.setFilter('usinas', ['in', ['get', 'c'], ['literal', [...ligadas]]]); montaFontes();
    subSel = s.subSel; janSel = s.janSel;
    if (s.sistema) sistema(true); else { $('#sistema').classList.remove('aberto'); $('#btSistema').setAttribute('aria-expanded', false); }
    marca(null);
    map.setPaintProperty('sel-lt', 'line-width', 4); map.setPaintProperty('sel-lt', 'line-opacity', 0.55); pinta();
    map.setPaintProperty('usinas', 'circle-radius', raioMW(0.42));
    map.setPaintProperty('gd', 'circle-radius', raioMW(0.9));
    map.easeTo({ ...s.cam, padding: { top: 0, bottom: 0, left: 0, right: 0 }, duration: 900 });
    if (s.atual) abre(s.atual.tipo, s.atual.i, false);
    try { const u = new URL(location.href); u.searchParams.delete('tour'); history.replaceState(null, '', u); } catch (e) {}
    $('#btTour').focus({ preventScroll: true });
  }

  /* proximidade para o som: zoom × linhas de alta tensão a até 160 px do centro, pesadas pela tensão; e as
     usinas na mesma caixa, pela potência de cada fonte, para o ambiente do mapa (vento onde há eólica etc.) */
  const SOM_FONTE = { UHE: 'agua', PCH: 'agua', CGH: 'agua', EOL: 'vento', UFV: 'sol' };
  let medePendente = false;
  function medeProximidade() {
    medePendente = false;
    if (!Som.ativo()) return;
    const z = map.getZoom(), pz = Math.max(0, Math.min(1, (z - 3.6) / 5.4));
    const c = map.project(map.getCenter()), r = 160;
    const fs = map.getLayer('lt') ? map.queryRenderedFeatures([[c.x - r, c.y - r], [c.x + r, c.y + r]], { layers: ['lt'] }) : [];
    let peso = 0; const vistas = new Set();
    for (const f of fs) { if (vistas.has(f.properties.i)) continue; vistas.add(f.properties.i); peso += Math.min(800, f.properties.kv) / 500; }
    const perto = Math.min(1, peso / 12);    // satura com umas 12 linhas de 500 kV na caixa, não com 5
    // sem linha de alta tensão por perto o zumbido quase some (antes ficava em 25% só pelo zoom)
    Som.perto(pz * (0.06 + 0.94 * perto));
    Som.zoom(pz);
    const us = map.getLayer('usinas') ? map.queryRenderedFeatures([[c.x - r, c.y - r], [c.x + r, c.y + r]], { layers: ['usinas'] }) : [];
    const mw = { agua: 0, vento: 0, sol: 0, termica: 0 }; let tot = 0; const vu = new Set();
    for (const f of us) { const p = f.properties; if (vu.has(p.i)) continue; vu.add(p.i); const k = SOM_FONTE[CLASSES[p.c]?.[0]] || 'termica'; mw[k] += p.mw || 0; tot += p.mw || 0; }
    // parte de cada fonte na potência à vista × quanto há (satura em 1,5 GW) × zoom
    const cheio = Math.min(1, Math.sqrt(tot / 1500)) * pz;
    Som.ambiente(Object.fromEntries(Object.entries(mw).map(([k, v]) => [k, tot ? cheio * v / tot : 0])));
  }
  map.on('move', () => { if (Som.ativo() && !medePendente) { medePendente = true; setTimeout(medeProximidade, 120); } });

  $('#btTour').addEventListener('click', entraTour);
  elT('tour-sair').addEventListener('click', sairTour);
  elT('tour-prox').addEventListener('click', proxima);
  elT('tour-ant').addEventListener('click', anterior);
  elT('tour-pausa').addEventListener('click', pausa);
  elT('tour-som').addEventListener('click', () => Som.alterna());
  elT('tour-som').hidden = !Som.existe();
  // som fora do tour: o botão do canto liga a abertura e o zumbido que segue a câmera
  const btSom = $('#btSom');
  btSom.hidden = !Som.existe();
  btSom.addEventListener('click', () => { Som.explora(!Som.exploraLigado()); medeProximidade(); });
  if (Som.existe() && Som.exploraLigado()) { Som.explora(true); map.once('idle', medeProximidade); }
  addEventListener('keydown', e => {
    if (TOUR.on || e.metaKey || e.ctrlKey || e.altKey || e.target.closest('input, textarea, select, [contenteditable]')) return;
    if (e.key === 'm' || e.key === 'M') btSom.click();
  });
  window.somEstado = () => Som.estado();
  window.tourProximidade = () => { medeProximidade(); return Som.estado(); };
  addEventListener('keydown', e => {
    if (!TOUR.on) return;
    if (e.key === 'Escape') { e.preventDefault(); sairTour(); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); proxima(); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); anterior(); }
    else if (e.key === ' ' && !e.target.closest('button')) { e.preventDefault(); pausa(); }
    else if (e.key === 'm' || e.key === 'M') Som.alterna();
  });
  // durante o tour o mapa não responde a clique, arrasto, roda nem teclado: a câmera é do roteiro
  // (clicar pausava e abria ficha escondida, e o tour parecia congelado); pausar é pelo ❚❚ ou espaço
  const MAOS = ['dragPan', 'scrollZoom', 'boxZoom', 'dragRotate', 'keyboard', 'doubleClickZoom', 'touchZoomRotate', 'touchPitch'];
  const maos = on => MAOS.forEach(h => map[h] && map[h][on ? 'enable' : 'disable']());
  // inspeção: a cena voa e para ali, sem relógio nem deriva (para ajustar câmera olhando captura)
  const parada = async i => { await cena(i); clearTimeout(TOUR.timer); TOUR.deriva = null; };
  window.tourCena = i => { elT('tour-inicio').hidden = true; if (!TOUR.on) entraTour().then(() => setTimeout(() => parada(i), 600)); else parada(i); };
  window.tourCamera = () => ({ pitch: map.getPitch(), bearing: map.getBearing(), zoom: map.getZoom(), maxPitch: map.getMaxPitch() });
  window.tourDuracao = () => ROTEIRO.reduce((a, c) => a + durDe(c), 0) * RAPIDO;
  // ?tour, ?tour=, ?tour=1, ?tour=en, ?tour=pt: qualquer um abre o tour (en/pt também escolhem o idioma)
  // o navegador só toca som depois de um gesto: o link abre uma tela de início e o clique em ▶ começa o tour já com som
  if (new URLSearchParams(location.search).has('tour')) {
    const tela = elT('tour-inicio');
    const fechaTela = () => { tela.hidden = true; };
    elT('tour-comeca').addEventListener('click', () => { fechaTela(); entraTour(); });
    elT('tour-explora').addEventListener('click', () => {
      fechaTela();
      try { const u = new URL(location.href); u.searchParams.delete('tour'); history.replaceState(null, '', u); } catch (e) {}
    });
    tela.addEventListener('keydown', e => { if (e.key === 'Escape') elT('tour-explora').click(); });
    map.once('idle', () => { tela.hidden = false; elT('tour-comeca').focus({ preventScroll: true }); });
  }
