#!/usr/bin/env python3
"""Séries mensais do SIN por subsistema (N, NE, S, SE e o total SIN), agregadas no beelink:
balanço de energia (carga e geração por fonte), custo marginal (CMO), energia armazenada (EAR),
corte de eólica e solar (curtailment) e intercâmbio internacional.

Gotchas (br_ons_dados_abertos.yml): id_subsistema tem espaço no fim desde 2026 (trim);
a linha 'SIN' do balanço já é o total (não somar com os subsistemas); restrição de eólica e
solar é de meia hora em MWmed (MWh = soma / 2) e a taxa de corte é
limitada / (gerada + limitada).

Saída: sin.json — {meses: ['AAAA-MM'…], sub: {N|NE|S|SE|SIN: {serie: [valor por mês]}}, pais: {…}}."""
import json
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
O = lambda t: pq(f"br_ons_dados_abertos/{t}")
SUBS = ["N", "NE", "S", "SE", "SIN"]

bal = consulta(f"""
SELECT trim(id_subsistema) s, strftime(date_trunc('month', din_instante), '%Y-%m') m, count(*) h,
  round(avg(val_carga)) carga, round(avg(val_gerhidraulica)) hid, round(avg(val_gertermica)) ter,
  round(avg(val_gereolica)) eol, round(avg(val_gersolar)) sol, round(avg(val_intercambio)) inter
FROM {O('balanco_energia_subsistema_ho')} GROUP BY ALL""")
print(f"balanço: {len(bal)} subsistema×mês")

# CMO semanal (R$/MWh): média das semanas que começam no mês. O SIN não tem CMO próprio.
cmo = consulta(f"""SELECT trim(id_subsistema) s, strftime(date_trunc('month', din_instante), '%Y-%m') m,
  round(avg(val_cmomediasemanal), 1) cmo FROM {O('cmo_se')} GROUP BY ALL""")
# EAR: último dia de cada mês; SIN = soma das energias dos subsistemas / soma das máximas
ear = consulta(f"""
WITH d AS (SELECT trim(id_subsistema) s, ear_data d, ear_max_subsistema mx, ear_verif_subsistema_mwmes v FROM {O('ear_subsistema_di')}),
f AS (SELECT s, strftime(d, '%Y-%m') m, arg_max(v, d) v, arg_max(mx, d) mx FROM d GROUP BY ALL)
SELECT s, m, round(100 * v / mx, 1) ear FROM f
UNION ALL SELECT 'SIN', m, round(100 * sum(v) / sum(mx), 1) FROM f GROUP BY m""")
corte = []
for fonte, t in (("eol", "restricao_coff_eolica_tm"), ("sol", "restricao_coff_fotovoltaica_tm")):
    corte += consulta(f"""
    WITH c AS (SELECT trim(id_subsistema) s, strftime(date_trunc('month', din_instante), '%Y-%m') m,
                      sum(val_geracao) / 2 g, sum(coalesce(val_geracaolimitada, 0)) / 2 l FROM {O(t)} GROUP BY ALL)
    SELECT '{fonte}' f, s, m, round(g / 1e3) gwh, round(l / 1e3) cortado_gwh FROM c
    UNION ALL SELECT '{fonte}', 'SIN', m, round(sum(g) / 1e3), round(sum(l) / 1e3) FROM c GROUP BY m""")
print(f"corte: {len(corte)} linhas")
pais = consulta(f"""SELECT nom_paisdestino p, strftime(date_trunc('month', din_instante), '%Y-%m') m, round(avg(val_intercambiomwmed)) mw
FROM {O('intercambio_internacional_ho')} GROUP BY ALL""")

meses = sorted({r["m"] for r in bal})
ix = {m: i for i, m in enumerate(meses)}
CAMPOS = ["carga", "hid", "ter", "eol", "sol", "inter", "cmo", "ear", "eol_gwh", "eol_cortado", "sol_gwh", "sol_cortado"]
sub = {s: {c: [None] * len(meses) for c in CAMPOS} for s in SUBS}
pouco = 0
for r in bal:
    if r["s"] not in sub:
        continue
    if r["h"] < 24 * 20:  # mês incompleto (o último) fica de fora
        pouco += 1
        continue
    for c in ("carga", "hid", "ter", "eol", "sol", "inter"):
        sub[r["s"]][c][ix[r["m"]]] = r[c]
for r in cmo:
    if r["s"] in sub and r["m"] in ix:
        sub[r["s"]]["cmo"][ix[r["m"]]] = r["cmo"]
for r in ear:
    if r["s"] in sub and r["m"] in ix:
        sub[r["s"]]["ear"][ix[r["m"]]] = r["ear"]
for r in corte:
    if r["s"] in sub and r["m"] in ix:
        sub[r["s"]][r["f"] + "_gwh"][ix[r["m"]]] = r["gwh"]
        sub[r["s"]][r["f"] + "_cortado"][ix[r["m"]]] = r["cortado_gwh"]
pa = {}
for r in pais:
    if r["m"] in ix:
        pa.setdefault(r["p"].strip().title(), [None] * len(meses))[ix[r["m"]]] = r["mw"]

(S / "sin.json").write_text(json.dumps({"meses": meses, "sub": sub, "pais": pa}, separators=(",", ":")))
print(f"{len(meses)} meses ({meses[0]} → {meses[-1]}), {pouco} subsistema×mês incompletos fora; países: {list(pa)}")

# conferência: ano de 2025 no SIN (gotchas: eólica 111,07 TWh e corte 43,93 TWh em 2025; solar 31,72 e 19,12)
a = [i for i, m in enumerate(meses) if m.startswith("2025")]
s = sub["SIN"]
twh = lambda c: sum(s[c][i] or 0 for i in a) / 1e3
print(f"2025 SIN: carga média {sum(s['carga'][i] for i in a) / len(a):,.0f} MWmed; eólica {twh('eol_gwh'):.2f} TWh, cortado {twh('eol_cortado'):.2f}; "
      f"solar {twh('sol_gwh'):.2f}, cortado {twh('sol_cortado'):.2f}; EAR dez/2025 {s['ear'][ix['2025-12']]}%")
