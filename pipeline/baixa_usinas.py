#!/usr/bin/env python3
"""Usinas em operação do SIGA (ANEEL) com coordenada; as sem coordenada válida caem na
sede do primeiro município de DscMuninicpios, marcadas como aproximadas.

Saída: usinas.json (colunar) — conferência: 22.829 usinas, ~220,9 GW, ~399 aproximadas."""
import json
import unicodedata
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
SIGA = pq("br_aneel_dadosabertos/siga_empreendimentos_geracao")
SEDE = pq("br_geobr_mapas/sede_municipal")

# classes do mapa: (código, rótulo). A ordem é a da legenda.
CLASSES = [
    ("UHE", "Hidrelétrica"), ("PCH", "PCH"), ("CGH", "CGH"), ("EOL", "Eólica"),
    ("UFV", "Solar"), ("GAS", "Gás natural"), ("OLEO", "Petróleo"), ("CARV", "Carvão"),
    ("BIO", "Biomassa"), ("UTN", "Nuclear"), ("OUT", "Outras fósseis"),
]
IDX = {c: i for i, (c, _) in enumerate(CLASSES)}


def classe(tipo, origem, fonte):
    if tipo in ("UHE", "PCH", "CGH", "EOL", "UFV", "UTN"):
        return tipo
    if origem == "Biomassa":
        return "BIO"
    return {"Gás natural": "GAS", "Petróleo": "OLEO", "Carvão mineral": "CARV"}.get(fonte, "OUT")


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return "".join(c for c in s if c.isalnum())


# Três CodCEG aparecem duas vezes com a mesma fase (gotcha siga_potencia_outorgada_inclui_nao_construido):
# fica a linha de maior potência fiscalizada.
rows = consulta(f"""
SELECT * FROM (
  SELECT CodCEG ceg, NomEmpreendimento nome, SigUFPrincipal uf, SigTipoGeracao tipo,
         DscOrigemCombustivel origem, DscFonteCombustivel fonte, NomFonteCombustivel comb,
         DatEntradaOperacao::VARCHAR ini, MdaPotenciaFiscalizadaKw kw,
         NumCoordNEmpreendimento lat, NumCoordEEmpreendimento lon, DscMuninicpios mun,
         DscPropriRegimePariticipacao dono, DscSubBacia bacia,
         row_number() OVER (PARTITION BY CodCEG ORDER BY MdaPotenciaFiscalizadaKw DESC NULLS LAST) r
  FROM {SIGA} WHERE DscFaseUsina = 'Operação') WHERE r = 1""")
print(f"{len(rows)} usinas em operação (CodCEG distinto), {sum(r['kw'] or 0 for r in rows) / 1e6:.2f} GW")

sedes = consulta(f"""SELECT nome_municipio n, sigla_uf uf, round(ST_Y(geometria), 4) lat, round(ST_X(geometria), 4) lon
FROM {SEDE} QUALIFY row_number() OVER (PARTITION BY id_municipio ORDER BY ano DESC) = 1""")
por_mun = {(norm(s["n"]), s["uf"]): (s["lat"], s["lon"]) for s in sedes}
print(f"{len(por_mun)} sedes municipais")


def valida(lat, lon):
    return lat is not None and lon is not None and -34 <= lat <= 6 and -74.5 <= lon <= -28.5 and (lat, lon) != (0, 0)


def primeiro_mun(txt):
    for parte in (txt or "").split(","):
        if " - " in parte:
            nome, uf = parte.rsplit(" - ", 1)
            p = por_mun.get((norm(nome), uf.strip()))
            if p:
                return p
    return None


# Sistemas individuais: ~16 mil registros de até 10 kW em nome de distribuidora, regime "(REG)",
# são painéis solares em casas de comunidades isoladas (13,1 mil da Equatorial Pará, 2,9 mil da
# Energisa MS). O SIGA os registra como usina com o NOME DO MORADOR e a coordenada da casa: não
# saem um a um. Viram um registro por município, na sede, sem nome (ap = 2, q = quantos).
SISTEMA_KW = 10


def individual(r):
    return (r["kw"] or 0) <= SISTEMA_KW and (r["dono"] or "").rstrip().endswith("(REG)")


# Usina pequena em nome de pessoa física (CGH de fazenda, "100% para Fulano (REG)"): o nome do
# dono não sai. Acima de 100 kW, ou com marca de pessoa jurídica, sai como no SIGA.
PJ = ("LTDA", "S.A", "S/A", " SA ", "EIRELI", " ME ", "COOPERATIVA", "CONDOMINIO", "CONDOMÍNIO", "ASSOCIA", "COMPANHIA",
      "CIA", "EMPRESA", "PREFEITURA", "MUNICIP", "ESTADO", "UNIVERSIDADE", "INSTITUTO", "FUNDA", "MITRA", "IGREJA",
      "SERVICO", "SERVIÇO", "CONSORCIO", "CONSÓRCIO", "ENERGIA", "AGRO", "INDUSTRIA", "INDÚSTRIA", "COMERCIO", "COMÉRCIO",
      "HOSPITAL", "CLUBE", "COLEGIO", "COLÉGIO", "ESCOLA", "BANCO", "HOLDING", "PARTICIPA", "GERACAO", "GERAÇÃO", "USINA")
ocultos = 0


def dono_publico(r):
    global ocultos
    d = (r["dono"] or "")[:300]
    if (r["kw"] or 0) > 100 or any(m in f" {d.upper()} " for m in PJ) or d in ("", "Não Informado"):
        return d
    ocultos += 1
    return "pessoa física (omitido)"


col = {k: [] for k in ("ceg", "nome", "uf", "c", "kw", "lat", "lon", "ap", "q", "ini", "comb", "mun", "dono", "bacia")}
aprox = sem = 0
grupos = {}
for r in rows:
    if individual(r):
        mun = (r["mun"] or "").split(",")[0].strip()
        ci = IDX[classe(r["tipo"], r["origem"], r["fonte"])]
        g = grupos.setdefault((mun, r["uf"], ci), {"kw": 0, "q": 0, "dono": {}, "c": ci, "ini": []})
        g["kw"] += r["kw"] or 0
        g["q"] += 1
        d = (r["dono"] or "").replace("100% para ", "").replace(" (REG)", "").strip()
        g["dono"][d] = g["dono"].get(d, 0) + 1
        if r["ini"]:
            g["ini"].append(r["ini"][:4])
        continue
    lat, lon, ap = r["lat"], r["lon"], 0
    if not valida(lat, lon):
        p = primeiro_mun(r["mun"])
        if not p:
            sem += 1
            continue
        (lat, lon), ap = p, 1
        aprox += 1
    col["ceg"].append(r["ceg"])
    col["nome"].append((r["nome"] or "").strip())
    col["uf"].append(r["uf"])
    col["c"].append(IDX[classe(r["tipo"], r["origem"], r["fonte"])])
    col["kw"].append(r["kw"] or 0)
    col["lat"].append(round(lat, 4))
    col["lon"].append(round(lon, 4))
    col["ap"].append(ap)
    col["q"].append(1)
    col["ini"].append((r["ini"] or "")[:10])
    col["comb"].append(r["comb"] or "")
    col["mun"].append(r["mun"] or "")
    col["dono"].append(dono_publico(r))
    col["bacia"].append((r["bacia"] or "").strip())

nind = 0
for (mun, uf, _), g in grupos.items():
    p = primeiro_mun(mun)
    if not p:
        sem += g["q"]
        continue
    nind += g["q"]
    ini = sorted(g["ini"])
    for k, v in (("ceg", ""), ("nome", f"Sistemas individuais em {mun.rsplit(' - ', 1)[0]}"), ("uf", uf), ("c", g["c"]),
                 ("kw", g["kw"]), ("lat", p[0]), ("lon", p[1]), ("ap", 2), ("q", g["q"]),
                 ("ini", f"{ini[0]}–{ini[-1]}" if ini else ""), ("comb", ""), ("mun", mun),
                 ("dono", max(g["dono"], key=g["dono"].get)), ("bacia", "")):
        col[k].append(v)
print(f"sistemas individuais (≤ {SISTEMA_KW} kW, distribuidora, REG): {nind} em {len(grupos)} municípios, "
      f"{sum(g['kw'] for g in grupos.values()) / 1e3:.1f} MW")

print(f"proprietário omitido (≤ 100 kW, sem marca de pessoa jurídica): {ocultos}")
col["classes"] = CLASSES
col["data"] = consulta(f"SELECT max(DatGeracaoConjuntoDados)::VARCHAR d FROM {SIGA}")[0]["d"]
(S / "usinas.json").write_text(json.dumps(col, ensure_ascii=False, separators=(",", ":")))
n = len(col["ceg"])
print(f"{n} no mapa: {n - aprox} com coordenada própria, {aprox} na sede do município, {sem} sem lugar")
for i, (c, rot) in enumerate(CLASSES):
    kw = sum(k for k, ci in zip(col["kw"], col["c"]) if ci == i)
    q = sum(k for k, ci in zip(col["q"], col["c"]) if ci == i)
    print(f"  {rot:16} {q:6}  {kw / 1e6:7.2f} GW")
