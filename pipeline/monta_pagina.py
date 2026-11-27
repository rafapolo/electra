#!/usr/bin/env python3
"""Escreve ../index.html a partir do template e os dados em ../dados/, um arquivo por bloco.

Cada bloco vira dados/<nome>.<hash8>.json.gz (zopfli), com o hash do conteúdo no nome: o
navegador guarda o arquivo e só baixa de novo o que mudou. A MapLibre vai junto, sem gzip
(o Pages comprime JS e CSS na transferência). A página só funciona servida por HTTP
(GitHub Pages, ou `python3 -m http.server` na raiz para conferir): por file:// o fetch falha."""
import gzip
import hashlib
import json
import shutil
from pathlib import Path

S = Path(__file__).parent
RAIZ = S.parent
DADOS = RAIZ / "dados"


try:  # zopfli escreve o mesmo gzip que o navegador já abre, ~5% menor (como no cantography)
    from zopfli.gzip import compress as _zopfli

    def comprime(cru):
        return _zopfli(cru, numiterations=15)
except ImportError:
    print("  (sem zopfli: gzip -9; pip install zopfli)")

    def comprime(cru):
        return gzip.compress(cru, 9, mtime=0)


def grava(nome, cru, ext):
    h = hashlib.sha256(cru).hexdigest()[:8]
    arq = DADOS / f"{nome}.{h}.{ext}"
    arq.write_bytes(cru)
    return arq


def bloco(nome, origem):
    cru = (S / origem).read_bytes()
    gz = comprime(cru)
    arq = grava(nome, gz, "json.gz")
    print(f"  {origem}: {len(cru) / 1e3:,.0f} kB -> gz {len(gz) / 1e3:,.0f} kB  ({arq.name})")
    return arq


shutil.rmtree(DADOS, ignore_errors=True)
DADOS.mkdir()
arquivos = {
    "maplibre": grava("maplibre-gl-4.7.1", (S / "vendor/maplibre-gl-4.7.1.js").read_bytes(), "js"),
    "maplibreCss": grava("maplibre-gl-4.7.1", (S / "vendor/maplibre-gl-4.7.1.css").read_bytes(), "css"),
    "dUf": bloco("uf", "uf.json"),
    "dUsinas": bloco("usinas", "usinas.json"),
    "dRede": bloco("rede", "rede.json"),
    "dGeracao": bloco("geracao", "geracao.json"),
    "dGd": bloco("gd", "gd.json"),
    "dSin": bloco("sin", "sin.json"),
}
for opcional, origem in (("dCcee", "ccee_usinas.json"),):
    if (S / origem).exists():
        arquivos[opcional] = bloco(opcional[1:].lower(), origem)
# a fonte mono (woff2 variável) sai do HTML: arquivo próprio, guardado entre deploys
import base64
arquivos["fonte"] = grava("mono", base64.b64decode((S / "fonte_mono.txt").read_text().strip()), "woff2")
caminhos = {k: str(v.relative_to(RAIZ)) for k, v in arquivos.items()}

# o que o primeiro quadro precisa começa a baixar junto com o HTML
pre = [f'<link rel="preload" href="{caminhos["maplibre"]}" as="script">',
       f'<link rel="preload" href="{caminhos["maplibreCss"]}" as="style">']
pre += [f'<link rel="preload" href="{caminhos[k]}" as="fetch" crossorigin="anonymous" fetchpriority="high">' for k in ("dUf", "dUsinas", "dRede")]
pre.append(f'<link rel="preload" href="{caminhos["fonte"]}" as="font" type="font/woff2" crossorigin="anonymous">')

tpl = (S / "template.html").read_text()
trocas = {
    "/*__FONTE__*/": caminhos["fonte"],
    "/*__I18N__*/": (S / "i18n.js").read_text(),
    "/*__SOM__*/": (S / "som.js").read_text(),
    "/*__TOUR__*/": (S / "tour.js").read_text(),
    "/*__ROTEIRO__*/": (RAIZ / "design" / "tour.json").read_text().replace("</", "<\\/"),
    "/*__DADOS__*/": json.dumps(caminhos),
    "/*__PRELOAD__*/": "\n".join(pre),
}
pagina = tpl
for k, v in trocas.items():
    assert k in pagina, f"marcador {k} sumiu do template"
    pagina = pagina.replace(k, v)
saida = RAIZ / "index.html"
saida.write_text(pagina)
total = sum(p.stat().st_size for p in DADOS.iterdir())
print(f"index.html: {saida.stat().st_size / 1e3:,.0f} kB; dados/: {total / 1e6:.2f} MB em {len(arquivos)} arquivos")
