  /* ---------- som do tour (Web Audio, gerado na hora, sem arquivo) ----------
     No molde do ../cantography: cadeia de saída com corte de grave, compressor, limitador e teto
     suave; uma sala de 3 s feita de ruído que morre; um pad de duas serras desafinadas que
     respira; sinos FM. Cada cena tem acorde e textura própria, tirados do que ela mostra:
       água (hidrelétrica): ruído grave, como queda d'água ao longe
       linha (transmissão): o zumbido de 60 Hz da rede brasileira, com faíscas raras
       vento (eólica): ruído em banda que sopra devagar; no corte, o mesmo vento picotado
       sol: notas agudas cintilando; telhados: uma chuva de notas pequenas (milhões de sistemas)
       isolado: um sino só, longe; seca: o pad fecha e as gotas espaçam
     O ♪ (#tour-som) liga e desliga e a escolha fica no navegador (electra-som). O áudio só nasce
     num gesto: tour aberto por link toca mudo até o primeiro toque ou tecla. */
  const Som = (() => {
    const CHAVE = 'electra-som';
    let ligado = true;
    try { ligado = localStorage.getItem(CHAVE) !== 'off'; } catch (e) {}
    let redeF, redeG, proximo = 0;
    let explora = false, noTour = false;
    try { explora = localStorage.getItem('electra-som-mapa') === 'on'; } catch (e) {}
    let ac = null, altura, saida, bus, molhado, padBus, padF, ruido, tex = null, hum = null, vozes = [], brilho = null, ativo = false;
    let amb = null, mixSol = 0;
    const hz = m => 440 * 2 ** ((m - 69) / 12);
    // acordes em ré (raiz D3 = 50), um por cena, e a escala das notas soltas
    const CENAS = {
      'abertura':   { ac: [50, 57, 60, 64, 65], esc: [62, 65, 69, 72, 74, 76], dens: 0.18, f: 700, tex: null },
      'belo-monte': { ac: [46, 53, 57, 62, 65], esc: [65, 69, 70, 74, 77], dens: 0.12, f: 520, tex: 'agua' },
      'linha-cc':   { ac: [43, 50, 53, 57, 62], esc: [62, 65, 67, 70, 74], dens: 0.10, f: 600, tex: 'linha' },
      'itaipu':     { ac: [41, 48, 52, 57, 60], esc: [65, 69, 72, 76, 77], dens: 0.12, f: 560, tex: 'agua' },
      'vento':      { ac: [48, 55, 59, 62, 64], esc: [67, 71, 72, 74, 76, 79], dens: 0.20, f: 900, tex: 'vento' },
      'corte':      { ac: [45, 52, 55, 60, 64], esc: [64, 67, 69, 72, 76], dens: 0.14, f: 750, tex: 'corte' },
      'sol':        { ac: [41, 48, 52, 55, 60], esc: [76, 79, 81, 84, 86, 88], dens: 0.34, f: 1300, tex: null },
      'matriz':     { ac: [50, 57, 62, 65, 69], esc: [69, 72, 74, 76, 81], dens: 0.16, f: 800, tex: null, pulso: 1.1 },
      'seca-2021':  { ac: [43, 50, 55, 58, 62], esc: [74, 77, 79], dens: 0.05, f: 300, tex: 'seca' },
      'preco-hora': { ac: [45, 52, 57, 60, 64], esc: [69, 72, 74, 76, 79, 81], dens: 0.28, f: 950, tex: 'linha', pulso: 1.8 },
      'telhados':   { ac: [48, 55, 60, 62, 67], esc: [79, 81, 84, 86, 88, 91], dens: 0.65, f: 1200, tex: null },
      'c-i':        { ac: [46, 53, 57, 62, 65], esc: [72, 74, 77, 79, 84], dens: 0.30, f: 1000, tex: null, pulso: 1.4 },
      'isolados':   { ac: [45, 52, 57, 60], esc: [81], dens: 0.025, f: 420, tex: 'agua-longe' },
      'planejado':  { ac: [46, 53, 57, 60, 65], esc: [65, 69, 72, 74, 77, 81], dens: 0.22, f: 1000, tex: 'linha-longe', arp: true },
      'fim':        { ac: [50, 57, 62, 66, 69], esc: [69, 74, 78, 81, 86], dens: 0.15, f: 900, tex: null },
    };

    function monta() {
      if (navigator.audioSession) navigator.audioSession.type = 'ambient';
      ac = new (window.AudioContext || window.webkitAudioContext)();
      const hp = ac.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 30;
      const comp = ac.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 3;
      const lim = ac.createDynamicsCompressor(); lim.threshold.value = -3; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.002; lim.release.value = 0.1;
      const teto = ac.createWaveShaper();
      teto.curve = Float32Array.from({ length: 1025 }, (_, i) => Math.tanh(((i - 512) / 512) * 1.2) / Math.tanh(1.2));
      const trim = ac.createGain(); trim.gain.value = 0.5;
      saida = ac.createGain(); saida.gain.value = 0;
      altura = ac.createGain(); altura.gain.value = 0.3; saida.connect(hp); hp.connect(comp); comp.connect(lim); lim.connect(altura); altura.connect(trim); trim.connect(teto); teto.connect(ac.destination);
      // a sala: ruído que morre em 3 s, agudo primeiro
      const sr = ac.sampleRate, n = Math.round(sr * 3), ir = ac.createBuffer(2, n, sr);
      for (let c = 0; c < 2; c++) {
        const d = ir.getChannelData(c); let lp = 0;
        for (let i = 0; i < n; i++) { const x = i / n; lp += (0.9 - 0.8 * x) * ((Math.random() * 2 - 1) - lp); d[i] = lp * (1 - x) ** 3 * 0.5; }
      }
      const sala = ac.createConvolver(); sala.buffer = ir;
      molhado = ac.createGain(); molhado.gain.value = 0.35;
      bus = ac.createGain(); bus.connect(saida); bus.connect(molhado); molhado.connect(sala); sala.connect(saida);
      padBus = ac.createGain(); padBus.gain.value = 0.55;
      padF = ac.createBiquadFilter(); padF.type = 'lowpass'; padF.frequency.value = 600; padF.Q.value = 0.6;
      padBus.connect(padF); padF.connect(bus);
      ruido = ac.createBuffer(1, sr * 2, sr);
      ruido.getChannelData(0).forEach((_, i, d) => { d[i] = Math.random() * 2 - 1; });
      // a rede: 60 Hz e harmônicas, sempre ligadas, com volume e aspereza dados pela proximidade
      redeF = ac.createBiquadFilter(); redeF.type = 'lowpass'; redeF.frequency.value = 300; redeF.Q.value = 1.5;
      redeG = ac.createGain(); redeG.gain.value = 0;
      redeF.connect(redeG); redeG.connect(bus);
      [[60, 0.5], [120, 0.4], [180, 0.3], [240, 0.18], [300, 0.1], [360, 0.06]].forEach(([fr, a]) => {
        const gg = ac.createGain(); gg.gain.value = a; gg.connect(redeF); osc('sawtooth', fr, gg, ac.currentTime).detune.value = Math.random() * 4 - 2;
      });
      // o zumbido de transformador "bate": uma leve modulação de 2 Hz
      const tremor = ac.createGain(); tremor.gain.value = 0.25; osc('sine', 2, tremor, ac.currentTime).connect(tremor); tremor.connect(redeG.gain);
    }
    const osc = (tipo, f, para, t, fim) => { const o = ac.createOscillator(); o.type = tipo; o.frequency.value = f; o.connect(para); o.start(t); if (fim) o.stop(fim); return o; };

    // pad: duas serras por nota, ±7 cents, entrada lenta; a troca de cena funde em 2,5 s
    function acorde(notas, t) {
      for (const v of vozes) { v.g.gain.cancelScheduledValues(t); v.g.gain.setValueAtTime(v.g.gain.value, t); v.g.gain.linearRampToValueAtTime(0, t + 2.5); v.os.forEach(o => o.stop(t + 2.7)); }
      vozes = notas.map((m, k) => {
        const g = ac.createGain();
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(k === 0 ? 0.075 : 0.045, t + 2.4);
        g.connect(padBus);
        const os = [-7, 7].map(d => { const o = osc('sawtooth', hz(m), g, t); o.detune.value = d; return o; });
        return { g, os };
      });
    }
    // sino FM com o parcial desafinado de sino de verdade
    function sino(m, vel, t, dec = 2.6, x = 0) {
      const f = hz(m), g = ac.createGain(), p = ac.createStereoPanner();
      p.pan.value = x; p.connect(bus);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.11 * vel, t + 0.004); g.gain.exponentialRampToValueAtTime(1e-4, t + dec);
      g.connect(p);
      const c = osc('sine', f, g, t, t + dec + 0.1);
      const mg = ac.createGain(); mg.gain.setValueAtTime(f * 1.4, t); mg.gain.exponentialRampToValueAtTime(f * 0.02, t + dec);
      mg.connect(c.frequency); osc('sine', f * 3.5, mg, t, t + dec + 0.1);
      const pg = ac.createGain(); pg.gain.setValueAtTime(0, t); pg.gain.linearRampToValueAtTime(0.025 * vel, t + 0.004); pg.gain.exponentialRampToValueAtTime(1e-4, t + dec * 0.35);
      pg.connect(p); osc('sine', f * 2.76, pg, t, t + dec * 0.4);
    }
    // batida grave e curta (a passagem do tempo na cena da matriz)
    function pulso(t) {
      const g = ac.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.14, t + 0.01); g.gain.exponentialRampToValueAtTime(1e-4, t + 1);
      g.connect(bus); const o = osc('sine', hz(38) * 1.5, g, t, t + 1.1); o.frequency.exponentialRampToValueAtTime(hz(38), t + 0.08);
    }
    function fonteRuido(t) { const s = ac.createBufferSource(); s.buffer = ruido; s.loop = true; s.start(t); return s; }

    // texturas: cada uma devolve { g, para(t) }
    function textura(tipo, t) {
      const g = ac.createGain(); g.gain.setValueAtTime(0, t); g.connect(bus);
      const coisas = [];
      const para = t2 => { g.gain.cancelScheduledValues(t2); g.gain.setValueAtTime(g.gain.value, t2); g.gain.linearRampToValueAtTime(0, t2 + 1.8); coisas.forEach(c => { try { c.stop(t2 + 2); } catch (e) {} }); if (r.faisca) clearInterval(r.faisca); };
      const r = { g, para };
      if (tipo === 'agua' || tipo === 'agua-longe') {
        const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = tipo === 'agua' ? 380 : 220;
        s.connect(f); f.connect(g); coisas.push(s);
        g.gain.linearRampToValueAtTime(tipo === 'agua' ? 0.22 : 0.1, t + 2.5);
      } else if (tipo === 'vento' || tipo === 'corte') {
        const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 650; f.Q.value = 1.2;
        const lfo = osc('sine', 0.13, ac.createGain(), t); const prof = ac.createGain(); prof.gain.value = 380; lfo.disconnect(); lfo.connect(prof); prof.connect(f.frequency);
        s.connect(f); coisas.push(s, lfo);
        if (tipo === 'corte') {
          // o vento cortado: um portão que fecha e abre, cada vez mais vezes
          const portao = ac.createGain(); f.connect(portao); portao.connect(g);
          for (let k = 0, x = t + 1.2; x < t + 30; k++) { const len = 0.35 + 0.5 * Math.random(); portao.gain.setValueAtTime(1, x); portao.gain.setValueAtTime(0.08, x + len); portao.gain.setValueAtTime(1, x + len + 0.18 + 0.2 * Math.random()); x += len + 0.4 + 0.6 * Math.random(); }
        } else f.connect(g);
        g.gain.linearRampToValueAtTime(0.3, t + 2.5);
      } else if (tipo === 'linha' || tipo === 'linha-longe') {
        // 60 Hz da rede, com 2ª e 3ª harmônicas (o que um alto-falante pequeno consegue tocar)
        const h = ac.createGain(); h.gain.value = 1; h.connect(g);
        [[60, 0.5], [120, 0.35], [180, 0.25], [240, 0.12]].forEach(([fr, a]) => { const gg = ac.createGain(); gg.gain.value = a; gg.connect(h); coisas.push(osc('sawtooth', fr, gg, t)); });
        const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900; h.disconnect(); h.connect(lp); lp.connect(g);
        g.gain.linearRampToValueAtTime(tipo === 'linha' ? 0.045 : 0.02, t + 2);
        if (tipo === 'linha') r.faisca = setInterval(() => { if (ativo && Math.random() < 0.35) faisca(ac.currentTime + 0.05); }, 900);
      } else if (tipo === 'seca') {
        const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 5000;
        s.connect(f); f.connect(g); coisas.push(s);
        g.gain.linearRampToValueAtTime(0.025, t + 3);
      }
      return r;
    }
    // faísca de alta tensão: estalo curto, filtrado, no canto
    function faisca(t) {
      const s = ac.createBufferSource(); s.buffer = ruido;
      const f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 3000 + 3000 * Math.random(); f.Q.value = 3;
      const g = ac.createGain(), p = ac.createStereoPanner(); p.pan.value = Math.random() * 1.6 - 0.8;
      g.gain.setValueAtTime(0.0, t); g.gain.linearRampToValueAtTime(0.09, t + 0.002); g.gain.exponentialRampToValueAtTime(1e-4, t + 0.06 + 0.05 * Math.random());
      s.connect(f); f.connect(g); g.connect(p); p.connect(bus); s.start(t, Math.random()); s.stop(t + 0.15);
    }
    // o voo da câmera: um sopro que sobe e desce com o movimento
    function voo(ms) {
      if (!ativo) return;
      const t = ac.currentTime, d = Math.max(0.6, ms / 1000);
      const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 0.9;
      f.frequency.setValueAtTime(250, t); f.frequency.exponentialRampToValueAtTime(1600, t + d * 0.5); f.frequency.exponentialRampToValueAtTime(300, t + d);
      const g = ac.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.11, t + d * 0.45); g.gain.linearRampToValueAtTime(0, t + d);
      s.connect(f); f.connect(g); g.connect(bus); s.stop(t + d + 0.1);
    }

    /* ambiente do mapa (fora do tour): uma camada por fonte, com volume dado pelo que está perto do centro
       da tela. Só eólicas à vista: vento; hidrelétricas: água; térmicas: um ronco grave; solar: um brilho fino
       e sinos agudos. Montado na primeira vez que o mapa pede, tudo começa em silêncio. */
    function montaAmbiente() {
      const t = ac.currentTime, camada = (montaFonte) => { const g = ac.createGain(); g.gain.value = 0; g.connect(bus); montaFonte(g); return g; };
      amb = {
        agua: camada(g => { const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420; s.connect(f); f.connect(g); }),
        vento: camada(g => {
          const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 700; f.Q.value = 1.1;
          const prof = ac.createGain(); prof.gain.value = 420; osc('sine', 0.11, prof, t).connect(prof); prof.connect(f.frequency);
          s.connect(f); f.connect(g);
        }),
        termica: camada(g => {
          const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 110; s.connect(f); f.connect(g);
          const o = ac.createGain(); o.gain.value = 0.5; o.connect(g); osc('sine', 46, o, t);
        }),
        sol: camada(g => { const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 7500; f.Q.value = 2; s.connect(f); f.connect(g); }),
      };
    }
    function ambiente(mix) {
      if (!ac || !ativo) return;
      const t = ac.currentTime, fora = noTour || !explora;
      if (!amb) { if (fora) return; montaAmbiente(); }
      const alvo = { agua: 0.2, vento: 0.28, termica: 0.32, sol: 0.035 };
      for (const k in amb) amb[k].gain.setTargetAtTime(fora ? 0 : alvo[k] * Math.min(1, (mix && mix[k]) || 0), t, 0.6);
      mixSol = fora ? 0 : Math.min(1, (mix && mix.sol) || 0);
    }
    // toque de escolha: curto, um por tipo de elemento, só com o som do mapa tocando
    function toque(tipo) {
      if (!ac || !ativo || !ligado || ac.state !== 'running') return;
      const t = ac.currentTime + 0.01, g = ac.createGain(); g.connect(bus);
      const env = (pico, dur) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pico, t + 0.006); g.gain.exponentialRampToValueAtTime(1e-4, t + dur); };
      if (tipo === 'agua') {          // gota: seno que cai de 1,4 kHz para 380 Hz
        env(0.22, 0.32); const o = osc('sine', 1400, g, t, t + 0.35); o.frequency.exponentialRampToValueAtTime(380, t + 0.09);
      } else if (tipo === 'vento') {  // sopro curto que sobe
        env(0.3, 0.45); const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 1.4;
        f.frequency.setValueAtTime(350, t); f.frequency.exponentialRampToValueAtTime(1800, t + 0.3); s.connect(f); f.connect(g); s.stop(t + 0.5);
      } else if (tipo === 'sol') {    // brilho: dois sinos agudos em quinta
        g.disconnect(); sino(91, 0.8, t, 1.1, -0.2); sino(98, 0.6, t + 0.06, 0.9, 0.2); return;
      } else if (tipo === 'termica') { // baque grave com chiado de combustão
        env(0.3, 0.5); const o = osc('sine', 90, g, t, t + 0.55); o.frequency.exponentialRampToValueAtTime(42, t + 0.25);
        const s = fonteRuido(t), f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 900; const gs = ac.createGain(); gs.gain.value = 0.25;
        s.connect(f); f.connect(gs); gs.connect(g); s.stop(t + 0.4);
      } else if (tipo === 'nuclear') { // tom grave e limpo com batimento lento
        env(0.18, 1.2); osc('sine', 110, g, t, t + 1.3); osc('sine', 110.8, g, t, t + 1.3);
      } else if (tipo === 'linha') {  // estalo de alta tensão com o zumbido de 60 Hz por trás
        g.disconnect(); faisca(t); faisca(t + 0.05);
        const z = ac.createGain(); z.connect(bus); z.gain.setValueAtTime(0, t); z.gain.linearRampToValueAtTime(0.07, t + 0.02); z.gain.exponentialRampToValueAtTime(1e-4, t + 0.45);
        [120, 180, 240].forEach(fr => osc('sawtooth', fr, z, t, t + 0.5)); return;
      } else if (tipo === 'se') {     // transformador: zumbido de 120 Hz que liga e desliga
        env(0.09, 0.4); [120, 240].forEach(fr => osc('square', fr, g, t, t + 0.45));
      } else {                        // município (GD): sino macio
        g.disconnect(); sino(81, 0.7, t, 1.6, 0); return;
      }
    }

    /* quanto mais perto, mais ruído elétrico: p ∈ [0, 1] vem do mapa (zoom × linhas de alta
       tensão perto do centro da tela, pesadas pela tensão). Volume e brilho do zumbido sobem
       com p, e as faíscas ficam mais frequentes. */
    // volume pelo zoom: de longe (Brasil inteiro) sutil, chegando perto sobe até o cheio
    function zoom(pz) {
      if (!ac) return;
      altura.gain.setTargetAtTime(0.3 + 0.7 * Math.min(1, Math.max(0, pz) / 0.7), ac.currentTime, 0.6);
    }
    function perto(p) {
      proximo = Math.max(0, Math.min(1, p));
      if (!ac || !ativo) return;
      const t = ac.currentTime;
      redeG.gain.setTargetAtTime(0.004 + 0.085 * proximo ** 1.4, t, 0.35);
      redeF.frequency.setTargetAtTime(220 + 3200 * proximo ** 1.6, t, 0.35);
    }
    let cenaAtual = null, arpK = 0, pulsoT = 0;
    function agenda() {
      // notas soltas: de 150 em 150 ms sorteia pela densidade da cena
      clearInterval(brilho);
      brilho = setInterval(() => {
        if (!ativo || !cenaAtual || ac.state !== 'running') return;
        const c = cenaAtual, t = ac.currentTime + 0.05;
        if (c.arp) { if (Math.random() < 0.5) sino(c.esc[arpK++ % c.esc.length], 0.55, t, 1.8, Math.sin(arpK) * 0.5); }
        else if (Math.random() < c.dens) sino(c.esc[Math.floor(Math.random() * c.esc.length)], 0.35 + 0.4 * Math.random(), t, c.dens > 0.5 ? 1.2 : 2.6, Math.random() * 1.4 - 0.7);
        if (c.pulso && t > pulsoT) { pulso(t); pulsoT = t + c.pulso; }
        if (Math.random() < 0.6 * proximo ** 2.2) faisca(t + Math.random() * 0.1);
        if (mixSol > 0.05 && Math.random() < 0.12 * mixSol) sino(84 + 3 * Math.floor(Math.random() * 4), 0.25 + 0.3 * mixSol, t, 1.4, Math.random() * 1.6 - 0.8);
      }, 150);
    }
    function cena(id) {
      if (!ac || !ativo) return;
      const c = CENAS[id] || CENAS.abertura, t = ac.currentTime + 0.02;
      cenaAtual = c; arpK = 0;
      acorde(c.ac, t);
      padF.frequency.setTargetAtTime(c.f, t, 1.2);
      if (tex) { tex.para(t); tex = null; }
      if (c.tex) tex = textura(c.tex, t);
      // a entrada de cada cena: a tônica do acorde duas oitavas acima, num sino
      sino(c.ac[0] + 24, 0.7, t + 0.3, 3.2, 0);
    }
    function sobe() { const t = ac.currentTime; saida.gain.cancelScheduledValues(t); saida.gain.setValueAtTime(saida.gain.value, t); saida.gain.linearRampToValueAtTime(ligado ? 0.9 : 0, t + 1.5); }
    function desce(s = 1.5) { if (!ac) return; const t = ac.currentTime; saida.gain.cancelScheduledValues(t); saida.gain.setValueAtTime(saida.gain.value, t); saida.gain.linearRampToValueAtTime(0, t + s); }
    function rotulo() {
      const tocando = !!(ligado && ac && ac.state === 'running');
      const b = document.getElementById('tour-som');
      if (b) { b.setAttribute('aria-pressed', tocando ? 'true' : 'false'); b.classList.toggle('mudo', !tocando); }
      // fora do tour, o botão do canto mostra se o som do mapa está ligado (ligado já conta, antes do 1º gesto)
      const m = document.getElementById('btSom');
      if (m) { const on = explora && ligado; m.setAttribute('aria-pressed', on ? 'true' : 'false'); m.classList.toggle('mudo', !on); }
      const aviso = document.getElementById('tour-som-aviso');
      if (aviso) aviso.hidden = !(ativo && ligado && ac && ac.state !== 'running');
    }
    // o navegador só deixa tocar depois de um gesto: qualquer toque ou tecla destrava
    function destrava() { if (ac && ativo && ligado && ac.state !== 'running') ac.resume().then(rotulo, () => {}); }
    ['pointerdown', 'keydown', 'touchend'].forEach(ev => addEventListener(ev, destrava, { capture: true, passive: true }));

    return {
      entra(tour = true) {
        if (!(window.AudioContext || window.webkitAudioContext)) return;
        if (tour) noTour = true;
        if (!ac) { monta(); ac.onstatechange = rotulo; }
        ativo = true;
        if (ligado) ac.resume().catch(() => {});
        sobe(); agenda(); rotulo();
      },
      cena,
      voo,
      perto,
      ambiente,
      toque,
      zoom,
      pausa(sim) { if (!ac || !ativo) return; if (sim) ac.suspend(); else if (ligado) ac.resume(); setTimeout(rotulo, 50); },
      sai() {
        if (!ac) return;
        noTour = false;
        // som do mapa ligado: sai do tour e volta à abertura, sem apagar
        if (explora && ligado) { cena('abertura'); return; }
        ativo = false; cenaAtual = null; clearInterval(brilho); ambiente(null);
        desce(1.5); proximo = 0; redeG.gain.setTargetAtTime(0, ac.currentTime, 0.3);
        if (tex) { tex.para(ac.currentTime); tex = null; }
        acorde([], ac.currentTime);
        setTimeout(() => { if (!ativo && ac.state === 'running') ac.suspend(); rotulo(); }, 2200);
      },
      alterna() {
        ligado = !ligado;
        try { localStorage.setItem(CHAVE, ligado ? 'on' : 'off'); } catch (e) {}
        if (ac && ativo) { if (ligado) { ac.resume(); sobe(); } else desce(0.4); }
        else if (ligado && ativo) Som.entra();
        rotulo();
      },
      // som do mapa fora do tour: a abertura (pad, sinos) e o zumbido da rede que segue a câmera
      explora(on) {
        explora = on;
        try { localStorage.setItem('electra-som-mapa', on ? 'on' : 'off'); } catch (e) {}
        if (on) {
          if (!ligado) { ligado = true; try { localStorage.setItem(CHAVE, 'on'); } catch (e) {} }
          if (!noTour) { Som.entra(false); cena('abertura'); }
        } else if (!noTour && ac) { explora = false; Som.sai(); }
        rotulo();
      },
      exploraLigado: () => explora && ligado,
      ativo: () => ativo,
      estado: () => ({ explora, ligado, ac: ac ? ac.state : null, ativo, vozes: vozes.length, textura: !!tex, proximo: Math.round(proximo * 100) / 100,
        ambiente: amb ? Object.fromEntries(Object.entries(amb).map(([k, g]) => [k, Math.round(g.gain.value * 1000) / 1000])) : null }),
      existe: () => !!(window.AudioContext || window.webkitAudioContext),
    };
  })();
