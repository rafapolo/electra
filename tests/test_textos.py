"""Interface text and the tour script: both languages, every key used exists, the 2-minute cap."""
import re

from conftest import RAIZ


def test_en_tem_todas_as_chaves_do_pt(i18n):
    falta = sorted(i18n["pt"] - i18n["en"])
    assert not falta, f"chaves sem inglês: {falta}"


def test_chaves_usadas_existem(i18n, template):
    codigo = template + (RAIZ / "pipeline" / "tour.js").read_text()
    usadas = set(re.findall(r"\bt\('([A-Za-z0-9_]+)'", codigo))
    usadas |= set(re.findall(r'data-t[pa]?="([A-Za-z0-9_]+)"', template))
    falta = sorted(usadas - i18n["pt"])
    assert not falta, f"chaves usadas e não definidas: {falta}"


def dur(frase):  # o mesmo cálculo de pipeline/tour.js (durDe)
    return min(16000, max(7000, 1500 + 65 * len(frase)))


def test_tour_nas_duas_linguas(roteiro):
    for c in roteiro:
        for k in ("frase", "frase_en", "kicker", "kicker_en"):
            assert c.get(k), f"cena {c['id']} sem {k}"


def test_tour_ids_unicos(roteiro):
    ids = [c["id"] for c in roteiro]
    assert len(ids) == len(set(ids))


def test_tour_cabe_em_dois_minutos(roteiro):
    for campo in ("frase", "frase_en"):
        total = sum(dur(c[campo]) + c.get("extra_ms", 0) for c in roteiro) / 1000
        assert total <= 120, f"tour em {campo}: {total:.0f} s"


def test_tour_som_para_cada_cena(roteiro):
    som = (RAIZ / "pipeline" / "som.js").read_text()
    for c in roteiro:
        assert re.search(rf"'{re.escape(c['id'])}'\s*:", som), f"som.js sem a cena {c['id']} em CENAS"


def test_tour_foco_existe_no_painel(roteiro, template):
    for c in roteiro:
        foco = (c.get("painel") or {}).get("foco")
        if foco:
            assert f'data-g="{foco}"' in template, f"cena {c['id']}: gráfico {foco} não existe"


def test_tour_ingles_em_dolar(roteiro):
    for c in roteiro:
        assert "R$" not in c["frase_en"], f"cena {c['id']}: preço em R$ no inglês"
