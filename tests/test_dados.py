"""The data files the page fetches: manifest, content hashes, format and the privacy rule."""
import hashlib
import json
import re

import sys

from conftest import RAIZ, abre

sys.path.insert(0, str(RAIZ / "pipeline"))
from privacidade import empresa  # noqa: E402

OBRIGATORIOS = {"maplibre", "maplibreCss", "dUf", "dUsinas", "dRede", "dGeracao", "dGd", "dSin", "fonte"}


def test_manifesto_tem_todos_os_blocos(manifesto):
    assert OBRIGATORIOS <= manifesto.keys()


def test_arquivos_existem_e_hash_bate(manifesto):
    for k, caminho in manifesto.items():
        arq = RAIZ / caminho
        assert arq.is_file(), f"{k}: {caminho} não existe"
        h = re.search(r"\.([0-9a-f]{8})\.[a-z0-9.]+$", arq.name)
        assert h, f"{k}: {arq.name} sem hash no nome"
        assert hashlib.sha256(arq.read_bytes()).hexdigest()[:8] == h.group(1), f"{k}: hash do nome não bate com o conteúdo"


def test_dados_sem_arquivo_orfao(manifesto):
    usados = {RAIZ / v for v in manifesto.values()}
    orfaos = [p.name for p in (RAIZ / "dados").iterdir() if p not in usados and p.name != "README.md"]
    assert not orfaos, f"arquivos em dados/ fora do manifesto: {orfaos}"


def test_preload_aponta_para_o_manifesto(html, manifesto):
    for href in re.findall(r'<link rel="preload" href="([^"]+)"', html):
        assert href in manifesto.values(), f"preload de {href}, que não está no manifesto"


def test_marcadores_trocados(html):
    assert "/*__" not in html, "sobrou marcador /*__X__*/ no index.html: rode monta_pagina.py"


def test_usinas_colunas_alinhadas(dados):
    u = dados["dUsinas"]
    n = len(u["ceg"])
    assert n > 6000
    for col in ("nome", "uf", "c", "kw", "lat", "lon", "ap"):
        assert len(u[col]) == n, f"usinas.{col} tem {len(u[col])} valores, ceg tem {n}"


def test_potencia_total_plausivel(dados):
    gw = sum(k or 0 for k in dados["dUsinas"]["kw"]) / 1e6
    assert 200 < gw < 260, f"potência total {gw:.1f} GW fora da faixa esperada"


def test_sistemas_individuais_sem_morador(dados):
    """Privacy: records ≤ 10 kW on homes (ap=2) are summed per municipality under a generic name;
    the owner field may only hold the distributor or another company, never the resident."""
    u = dados["dUsinas"]
    for i, ap in enumerate(u["ap"]):
        if ap != 2:
            continue
        assert u["nome"][i].startswith(("Sistemas individuais", "Individual systems")), u["nome"][i]
        assert not u["dono"][i] or empresa(u["dono"][i]), f"dono que não parece empresa: {u['dono'][i]}"


def test_sin_tem_series_novas(dados):
    s = dados["dSin"]
    for k in ("acl", "usd", "emis"):
        assert k in s, f"sin.json sem {k}"


CNPJ = re.compile(r"\b\d{14}\b|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")


def test_blocos_agregados_sem_cnpj(manifesto):
    """The CCEE hourly table carries each load's name and CNPJ: only aggregates may leave the lake."""
    for k in ("dSin", "dDist", "dCcee"):
        if k in manifesto:
            texto = json.dumps(abre(RAIZ / manifesto[k]), ensure_ascii=False)
            assert not CNPJ.search(texto), f"{k} contém algo com cara de CNPJ: {CNPJ.search(texto).group()}"


def test_curva_do_dia(dados):
    p = dados["dSin"]["perfil"]
    for k in ("SE", "S", "NE", "N"):
        assert len(p[k]["carga"]) == 24 and len(p[k]["pld"]) == 24
        assert all(v > 0 for v in p[k]["carga"]), k
    assert p["usd"] > 1


def test_distribuidoras_plausiveis(dados):
    d = dados["dDist"]
    assert 5 < d["br"]["dec"] < 30 and 2 < d["br"]["fec"] < 15, d["br"]
    gd = {a for a in dados["dGd"]["ag"] if a}
    sem = gd - d["d"].keys()
    assert len(sem) <= 2, f"distribuidoras da GD sem tarifa nem DEC: {sem}"
    for s, v in d["d"].items():
        if "a4p" in v and "a4f" in v:
            assert v["a4p"] > v["a4f"] > 0, f"{s}: ponta não é mais cara que fora ponta"
