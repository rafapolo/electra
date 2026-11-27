#!/usr/bin/env python3
"""Injeta os dados (gzip + base64), a MapLibre e a fonte no template e escreve ../index.html."""
import base64
import gzip
from pathlib import Path

S = Path(__file__).parent


try:  # zopfli escreve o mesmo gzip que o navegador já abre, ~5% menor (como no cantography)
    from zopfli.gzip import compress as _zopfli

    def comprime(cru):
        return _zopfli(cru, numiterations=15)
except ImportError:
    print("  (sem zopfli: gzip -9; pip install zopfli)")

    def comprime(cru):
        return gzip.compress(cru, 9, mtime=0)


def embutir(nome):
    cru = (S / nome).read_bytes()
    gz = comprime(cru)
    b64 = base64.b64encode(gz).decode()
    print(f"  {nome}: {len(cru) / 1e3:,.0f} kB -> gz {len(gz) / 1e3:,.0f} -> base64 {len(b64) / 1e3:,.0f}")
    return b64


tpl = (S / "template.html").read_text()
trocas = {
    "/*__FONTE__*/": (S / "fonte_mono.txt").read_text().strip(),
    "/*__I18N__*/": (S / "i18n.js").read_text(),
    "/*__SOM__*/": (S / "som.js").read_text(),
    "/*__TOUR__*/": (S / "tour.js").read_text(),
    "/*__ROTEIRO__*/": (S.parent / "design" / "tour.json").read_text().replace("</", "<\\/"),
    "/*__MAPLIBRE__*/": embutir("vendor/maplibre-gl-4.7.1.js"),
    "/*__MAPLIBRECSS__*/": embutir("vendor/maplibre-gl-4.7.1.css"),
    "/*__UF__*/": embutir("uf.json"),
    "/*__USINAS__*/": embutir("usinas.json"),
    "/*__REDE__*/": embutir("rede.json"),
    "/*__GERACAO__*/": embutir("geracao.json"),
    "/*__GD__*/": embutir("gd.json"),
    "/*__SIN__*/": embutir("sin.json"),
}
pagina = tpl
for k, v in trocas.items():
    assert k in pagina, f"marcador {k} sumiu do template"
    pagina = pagina.replace(k, v)
saida = S.parent / "index.html"
saida.write_text(pagina)
print(f"index.html: {saida.stat().st_size / 1e6:.1f} MB")
