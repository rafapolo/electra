#!/usr/bin/env python3
"""Rede básica: linhas de transmissão com o traçado da EPE (existentes e planejadas) casadas
aos atributos do ONS, e subestações do ONS com a capacidade de transformação.

Saída: rede.json — conferência: 1.875 LT ativas do ONS (196.932 km), 2.243 traçados EPE
existentes + 433 planejados, 909 subestações ONS por nome, 1.834 transformadores (471 GVA)."""
import json
import re
import unicodedata
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
LT = pq("br_ons_dados_abertos/linha_transmissao")
SE = pq("br_ons_dados_abertos/subestacao")
TR = pq("br_ons_dados_abertos/capacidade_transformacao")
EX = pq("br_epe_webmap/linhas_transmissao_existente")
PL = pq("br_epe_webmap/linhas_transmissao_planejada")
SEP = pq("br_epe_webmap/subestacoes_planejada")
TOL = 0.005  # simplificação do traçado, em graus (~500 m)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return "".join(c for c in s if c.isalnum())


def arred(c):
    return [arred(x) for x in c] if isinstance(c[0], list) else [round(c[0], 3), round(c[1], 3)]


def geo(g):
    g = g if isinstance(g, dict) else json.loads(g)
    cs = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
    return [arred(c) for c in cs]


# ---- ONS: linhas ativas (em operação e não desativadas) ----
ons = consulta(f"""SELECT trim(nom_linhadetransmissao) nome, trim(nom_subestacao_de) de, trim(nom_subestacao_para) para,
  val_niveltensao_kv kv, trim(nom_agenteproprietario) dono, val_comprimento km, trim(nom_tipoderede) rede,
  dat_entradaoperacao::VARCHAR ini, id_estado_terminalde ufde, id_estado_terminalpara ufpara,
  val_capacoperlongasemlimit cap
FROM {LT} WHERE dat_desativacao IS NULL AND dat_entradaoperacao IS NOT NULL""")
print(f"ONS: {len(ons)} LT ativas, {sum(o['km'] or 0 for o in ons):,.0f} km")


def circ(txt):
    m = re.search(r"C\s*(\d+)", txt or "")
    return m.group(1) if m else "1"


def chave_ons(o):
    # nome ONS: 'LT  230 kV CRUZEIRO SUL         / FEIJO                C 1  AC'
    m = re.search(r"/\s*\S.*?\s+C\s*(\d+)", o["nome"])
    return (int(o["kv"] or 0), frozenset((norm(o["de"]), norm(o["para"]))), m.group(1) if m else "1")


por_chave = {}
for o in ons:
    por_chave.setdefault(chave_ons(o), []).append(o)
por_pontas = {}
for o in ons:
    por_pontas.setdefault((int(o["kv"] or 0), frozenset((norm(o["de"]), norm(o["para"])))), []).append(o)

# ---- EPE: traçado ----
ex = consulta(f"""SELECT nome, tensao kv, concession dono, extensao km, ano_opera ano,
  ST_AsGeoJSON(ST_SimplifyPreserveTopology(geometria, {TOL})) gj FROM {EX}""")
pl = consulta(f"""SELECT nome, tensao kv, ano_planej ano, ST_Length_Spheroid(geometria) / 1000 km,
  ST_AsGeoJSON(ST_SimplifyPreserveTopology(geometria, {TOL})) gj FROM {PL}""")
print(f"EPE: {len(ex)} traçados existentes, {len(pl)} planejados ({sum(p['km'] or 0 for p in pl):,.0f} km pela geometria)")


def pontas_epe(nome):
    # 'LT 230 kV Firminópolis - Trindade, C1' -> (de, para, circuito)
    m = re.match(r"\s*LT\s+[\d,.]+\s*kV\s+(.+?)\s+-\s+(.+?)(?:,\s*C\s*(\d+))?\s*$", nome or "", re.I)
    if not m:
        return None
    return norm(m.group(1)), norm(m.group(2)), m.group(3) or "1"


import math

# coordenada de cada subestação do ONS por nome (+UF), para as pontas das LT
xy = {}
for s in consulta(f"""SELECT trim(nom_subestacao) n, id_estado uf, avg(val_latitude) lat, avg(val_longitude) lon
FROM {SE} WHERE val_latitude IS NOT NULL GROUP BY ALL"""):
    xy[(norm(s["n"]), s["uf"])] = (s["lon"], s["lat"])
    xy.setdefault((norm(s["n"]), None), (s["lon"], s["lat"]))


def ponto_se(nome, uf):
    return xy.get((norm(nome), uf)) or xy.get((norm(nome), None))


def dist(a, b):  # km, aproximação equiretangular
    return math.hypot((a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), a[1] - b[1]) * 111.2


TOL_PONTA = 10  # km entre a ponta do traçado e a subestação do ONS
duas = 0
for o in ons:
    o["A"], o["B"] = ponto_se(o["de"], o["ufde"]), ponto_se(o["para"], o["ufpara"])
    duas += bool(o["A"] and o["B"])
print(f"LT do ONS com as duas pontas localizadas: {duas} / {len(ons)}")

geos = [geo(e["gj"]) for e in ex]
par = [None] * len(ex)
usados = set()
# 1ª passada: nome (tensão + pontas + circuito)
for i, e in enumerate(ex):
    p = pontas_epe(e["nome"])
    if not p:
        continue
    cands = por_chave.get((int(e["kv"] or 0), frozenset(p[:2]), p[2])) or por_pontas.get((int(e["kv"] or 0), frozenset(p[:2])))
    livres = [c for c in cands or [] if id(c) not in usados]
    if livres:
        par[i] = livres[0]
        usados.add(id(livres[0]))
por_nome = sum(p is not None for p in par)
# 2ª passada: geometria — as pontas do traçado contra as subestações de/para, mesma tensão, guloso pelo erro
pares = []
for i, e in enumerate(ex):
    if par[i]:
        continue
    g = geos[i]
    a, b = g[0][0], g[-1][-1]
    for j, o in enumerate(ons):
        if id(o) in usados or not (o["A"] and o["B"]) or int(o["kv"] or 0) != int(e["kv"] or 0):
            continue
        erro = min(max(dist(a, o["A"]), dist(b, o["B"])), max(dist(a, o["B"]), dist(b, o["A"])))
        if erro <= TOL_PONTA:
            pares.append((erro, i, j))
for erro, i, j in sorted(pares):
    if par[i] is None and id(ons[j]) not in usados:
        par[i] = ons[j]
        usados.add(id(ons[j]))
casou = sum(p is not None for p in par)
print(f"casamento EPE→ONS: {por_nome} pelo nome + {casou - por_nome} pelas pontas (≤ {TOL_PONTA} km)")

linhas = []
for i, e in enumerate(ex):
    o = par[i]
    linhas.append({
        "n": e["nome"], "kv": e["kv"] or 0, "d": (o["dono"] if o else None) or e["dono"] or "",
        "km": round(o["km"] if o and o["km"] else (e["km"] or 0), 1), "a": e["ano"] or 0, "st": 0,
        "ons": 1 if o else 0, "cap": o["cap"] if o else None, "rb": (o["rede"] if o else ""),
        "g": geos[i],
    })
print(f"traçado EPE casado ao ONS: {casou} / {len(ex)} ({100 * casou / len(ex):.1f}%); "
      f"LT do ONS com traçado: {len(usados)} / {len(ons)} ({100 * len(usados) / len(ons):.1f}%)")
for p in pl:
    linhas.append({"n": p["nome"], "kv": p["kv"] or 0, "d": "", "km": round(p["km"] or 0, 1), "a": p["ano"] or 0,
                   "st": 1, "ons": 0, "cap": None, "rb": "", "g": geo(p["gj"])})

# ---- Subestações (ONS) + transformação ----
ses = consulta(f"""SELECT id_subestacao id, any_value(trim(nom_subestacao)) nome, any_value(id_estado) uf,
  any_value(trim(nom_agente_principal)) dono, any_value(id_subsistema) sub,
  list(DISTINCT val_niveltensao ORDER BY val_niveltensao DESC) kvs,
  avg(val_latitude) lat, avg(val_longitude) lon
FROM {SE} WHERE val_latitude IS NOT NULL GROUP BY 1""")
tr = consulta(f"""SELECT trim(nom_subestacao) nome, id_estado uf, count(*) n, sum(val_potencianominal_mva) mva
FROM {TR} WHERE dat_desativacao IS NULL GROUP BY ALL""")
print(f"ONS: {len(ses)} subestações com coordenada ({len({s['nome'] for s in ses})} nomes); "
      f"transformadores ativos {sum(t['n'] for t in tr)}, {sum(t['mva'] or 0 for t in tr) / 1e3:,.0f} GVA")
trk = {(norm(t["nome"]), t["uf"]): t for t in tr}
# a mesma SE pode ter vários id_subestacao (um por pátio): o transformador vai para o primeiro
se_out, tr_casado, vistos = [], 0, set()
for s in sorted(ses, key=lambda s: -(s["kvs"][0] or 0)):
    k = (norm(s["nome"]), s["uf"])
    t = trk.get(k) if k not in vistos else None
    vistos.add(k)
    if t:
        tr_casado += t["n"]
    se_out.append({"n": s["nome"], "uf": s["uf"], "d": s["dono"] or "", "sub": (s["sub"] or "").strip(),
                   "kv": [int(v) for v in s["kvs"] if v], "lat": round(s["lat"], 4), "lon": round(s["lon"], 4),
                   "tr": t["n"] if t else 0, "mva": round(t["mva"] or 0) if t else 0, "st": 0})
print(f"transformadores casados a subestação por nome+UF: {tr_casado} / {sum(t['n'] for t in tr)}")

sep = consulta(f"""SELECT nome, tensao, ano_opera ano, ST_Y(ST_Centroid(geometria)) lat, ST_X(ST_Centroid(geometria)) lon
FROM {SEP} WHERE geometria IS NOT NULL""")
for s in sep:
    se_out.append({"n": s["nome"], "uf": "", "d": "", "sub": "", "kv": [int(x) for x in re.findall(r"\d+", s["tensao"] or "")],
                   "lat": round(s["lat"], 4), "lon": round(s["lon"], 4), "tr": 0, "mva": 0, "st": 1, "a": s["ano"]})
print(f"EPE: {len(sep)} subestações planejadas")

(S / "rede.json").write_text(json.dumps({"lt": linhas, "se": se_out}, ensure_ascii=False, separators=(",", ":")))
print(f"rede.json: {(S / 'rede.json').stat().st_size / 1e6:.1f} MB")

if __name__ == "__main__" and __import__("os").environ.get("DIAG"):
    import random
    random.seed(1)
    nao = [e["n"] for e in linhas if e["st"] == 0 and not e["ons"]]
    print("EPE sem ONS:", *random.sample(nao, 15), sep="\n  ")
    sobra = [o["nome"] for o in ons if id(o) not in usados]
    print("ONS sem EPE:", *random.sample(sobra, 15), sep="\n  ")
