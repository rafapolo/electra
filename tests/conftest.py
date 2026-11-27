"""Fixtures shared by the tests: they read the versioned product (index.html, dados/, design/tour.json,
pipeline/*.js), never the gitignored pipeline JSON, so they run the same in CI and locally."""
import gzip
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def html():
    return (RAIZ / "index.html").read_text()


@pytest.fixture(scope="session")
def template():
    return (RAIZ / "pipeline" / "template.html").read_text()


@pytest.fixture(scope="session")
def manifesto(html):
    m = re.search(r'<script id="dados" type="application/json">(.*?)</script>', html, re.S)
    assert m, "index.html sem o manifesto <script id=dados>"
    return json.loads(m.group(1))


def abre(caminho: Path):
    b = caminho.read_bytes()
    return json.loads(gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b)


@pytest.fixture(scope="session")
def dados(manifesto):
    return {k: abre(RAIZ / v) for k, v in manifesto.items() if v.endswith(".json.gz")}


@pytest.fixture(scope="session")
def roteiro():
    return json.loads((RAIZ / "design" / "tour.json").read_text())["cenas"]


@pytest.fixture(scope="session")
def i18n():
    """Evaluates pipeline/i18n.js (a fragment with `const I18N = {...}`) and returns {pt: [keys], en: [keys]}."""
    js = shutil.which("bun") or shutil.which("node")
    if not js:
        pytest.skip("neither bun nor node available")
    src = (RAIZ / "pipeline" / "i18n.js").read_text()
    prog = src + "\nconsole.log(JSON.stringify({pt: Object.keys(I18N.pt), en: Object.keys(I18N.en)}));"
    saida = subprocess.run([js, "-e", prog], capture_output=True, text=True, check=True).stdout
    return {k: set(v) for k, v in json.loads(saida).items()}
