"""Smoke test in Playwright's bundled chromium (never the installed Chrome): the page loads with no JS
error on desktop and phone, Brazil fits the phone screen and the largest circles stay in proportion.
Skipped when playwright or its browser is missing (`python -m playwright install chromium-headless-shell`)."""
import functools
import http.server
import socket
import threading

import pytest

from conftest import RAIZ

sync_api = pytest.importorskip("playwright.sync_api")

BRASIL = [[-74.1, -33.8], [-34.7, 5.3]]
# guarda a instância do mapa (a página a mantém dentro de uma IIFE)
GANCHO = """
// envolve o construtor no instante em que a MapLibre se define (um setInterval perdia a corrida
// quando o script carregava e o mapa nascia no mesmo tique)
let _ml;
Object.defineProperty(window, 'maplibregl', { configurable: true, get: () => _ml, set: v => {
  const M = v.Map;
  if (M && !M.__gancho) {
    const N = function (o) { const m = new M(o); window.__mapa = m; return m; };
    N.prototype = M.prototype; N.__gancho = true;
    try { v.Map = N; } catch (e) { v = Object.assign(Object.create(v), { Map: N }); }
  }
  _ml = v;
} });
"""
TELAS = {"desktop": (1440, 900, False), "celular": (390, 844, True), "celular-pequeno": (360, 740, True)}


@pytest.fixture(scope="module")
def url():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", porta), h)
    srv.handle_error = lambda *a: None  # o navegador fecha conexões no meio (página fechada): sem ruído
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{porta}/"
    srv.shutdown()


@pytest.fixture(scope="module")
def navegador():
    with sync_api.sync_playwright() as p:
        try:
            # WebGL por software: o runner do CI não tem GPU
            b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        except Exception as e:  # navegador não instalado
            pytest.skip(f"chromium do playwright indisponível: {e}")
        try:
            yield b
        finally:
            b.close()


def abre(navegador, url, tela):
    w, h, cel = TELAS[tela]
    pg = navegador.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if cel else 1, is_mobile=cel, has_touch=cel)
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.add_init_script(GANCHO)
    pg.goto(url)
    # loaded() oscila enquanto o mapa redesenha; a camada de usinas só existe depois do load
    pg.wait_for_function("!document.querySelector('#carregando') && window.__mapa && __mapa.getLayer('usinas')", timeout=30000)
    pg.wait_for_timeout(300)
    return pg, erros


@pytest.mark.parametrize("tela", TELAS)
def test_abre_sem_erro(navegador, url, tela):
    pg, erros = abre(navegador, url, tela)
    try:
        assert not erros, erros
        assert pg.evaluate("__mapa.getLayer('usinas') && __mapa.getLayer('lt') && 1")
    finally:
        pg.close()


@pytest.mark.parametrize("tela", ["celular", "celular-pequeno"])
def test_brasil_cabe_centralizado_no_celular(navegador, url, tela):
    pg, _ = abre(navegador, url, tela)
    try:
        r = pg.evaluate("""b => { const m = __mapa, a = m.project(b[0]), z = m.project(b[1]);
          return { x0: a.x, x1: z.x, y0: z.y, y1: a.y, w: innerWidth, h: innerHeight }; }""", BRASIL)
        assert r["x0"] >= -2 and r["x1"] <= r["w"] + 2, f"o país sai pela lateral: {r}"
        assert r["y0"] >= 0 and r["y1"] <= r["h"], f"o país sai por cima ou por baixo: {r}"
        folga_esq, folga_dir = r["x0"], r["w"] - r["x1"]
        assert abs(folga_esq - folga_dir) <= 0.05 * r["w"], f"fora do centro: {folga_esq:.0f} px à esquerda, {folga_dir:.0f} à direita"
        assert (r["x1"] - r["x0"]) >= 0.85 * r["w"], f"o país ocupa só {(r['x1'] - r['x0']) / r['w']:.0%} da largura"
    finally:
        pg.close()


@pytest.mark.parametrize("tela", TELAS)
def test_maior_circulo_proporcional_a_tela(navegador, url, tela):
    """Belo Monte (11 GW) must not cover more than 4% of the screen width in radius at the start view."""
    pg, _ = abre(navegador, url, tela)
    try:
        # o worker da fonte GeoJSON pode ainda não ter cortado as feições (CI lento)
        pg.wait_for_function("__mapa.querySourceFeatures('usinas').length > 1000", timeout=30000)
        r = pg.evaluate("""() => { const m = __mapa;
          const raio = m.getLayer('usinas').paint.get('circle-radius');
          const f = m.querySourceFeatures('usinas').reduce((a, b) => (b.properties.mw > (a?.properties.mw ?? 0) ? b : a), null);
          return { r: raio.evaluate({ zoom: m.getZoom() }, f), mw: f.properties.mw, w: innerWidth }; }""")
        assert r["mw"] > 10000
        assert r["r"] <= 0.04 * r["w"], f"maior círculo com raio {r['r']:.1f} px numa tela de {r['w']} px"
    finally:
        pg.close()


@pytest.mark.parametrize("tela", ["desktop", "celular"])
def test_sugestoes_da_busca_opacas(navegador, url, tela):
    pg, _ = abre(navegador, url, tela)
    try:
        pg.fill("#q", "sao")
        pg.wait_for_function("document.querySelectorAll('#sugestoes li').length > 0")
        fundo = pg.evaluate("getComputedStyle(document.querySelector('#sugestoes')).backgroundColor")
        assert fundo.startswith("rgb(") or fundo.endswith(", 1)"), f"lista de sugestões translúcida: {fundo}"
    finally:
        pg.close()


@pytest.mark.parametrize("tela", TELAS)
def test_barra_de_cima_alinhada(navegador, url, tela):
    """Tour, About, sound and language: one row, same height, inside the screen."""
    pg, _ = abre(navegador, url, tela)
    try:
        rs = pg.evaluate("""[...document.querySelectorAll('#canto > *')].filter(e => getComputedStyle(e).display !== 'none')
          .map(e => { const r = e.getBoundingClientRect(); return { id: e.id, l: r.left, r: r.right, t: r.top, h: r.height }; })""")
        ids = [r["id"] for r in rs]
        assert ids[:2] == ["btTour", "btNotas"] and ids[-1] == "linguas", ids
        assert len({round(r["h"]) for r in rs}) == 1, f"alturas diferentes: {rs}"
        assert len({round(r["t"]) for r in rs}) == 1, f"fora da mesma linha: {rs}"
        w = pg.evaluate("innerWidth")
        assert rs[0]["l"] >= 0 and rs[-1]["r"] <= w, rs
    finally:
        pg.close()


def test_card_e_painel_de_operacao_se_excluem(navegador, url):
    """Opening the system panel closes the card, and opening a card closes the panel."""
    pg, _ = abre(navegador, url + "#gd/0", "desktop")
    try:
        aberto = "({ ficha: document.querySelector('#ficha').classList.contains('aberta'), sis: document.querySelector('#sistema').classList.contains('aberto') })"
        pg.wait_for_function("document.querySelector('#ficha').classList.contains('aberta')", timeout=15000)
        pg.click("#btSistema")
        pg.wait_for_function("document.querySelector('#sistema').classList.contains('aberto')", timeout=15000)
        assert pg.evaluate(aberto) == {"ficha": False, "sis": True}
        pg.fill("#q", "itaipu")
        pg.wait_for_function("document.querySelectorAll('#sugestoes li').length > 0")
        pg.click("#sugestoes li")
        pg.wait_for_function("document.querySelector('#ficha').classList.contains('aberta')", timeout=15000)
        assert pg.evaluate(aberto) == {"ficha": True, "sis": False}
    finally:
        pg.close()


@pytest.mark.parametrize("tela", ["desktop", "celular"])
def test_painel_de_operacao_abaixo_da_barra(navegador, url, tela):
    """The system panel stops below the top bar, and a click does not leave a focus ring on its ✕."""
    pg, _ = abre(navegador, url, tela)
    try:
        if TELAS[tela][2]:
            pg.evaluate("document.querySelector('#lado').classList.remove('recolhido')")
        pg.click("#btSistema")
        pg.wait_for_function("document.querySelector('#sistema').classList.contains('aberto') && document.querySelector('#graficos figure')", timeout=15000)
        pg.evaluate("document.querySelector('#graficos').scrollIntoView({block: 'end'})")
        r = pg.evaluate("""() => ({ barra: Math.max(...[...document.querySelectorAll('#canto > *')].map(e => e.getBoundingClientRect().bottom)),
          painel: document.querySelector('#sistema').getBoundingClientRect().top,
          anel: document.querySelector('#fecharSis').matches(':focus-visible') })""")
        assert r["painel"] >= r["barra"], f"o painel sobe por baixo da barra: {r}"
        assert not r["anel"], "o ✕ do painel ficou com anel de foco depois de um clique"
    finally:
        pg.close()
