#!/usr/bin/env python3
"""Séries mensais do SIN por subsistema (N, NE, S, SE e o total SIN), agregadas no beelink:
balanço de energia (carga e geração por fonte), custo marginal (CMO), energia armazenada (EAR),
corte de eólica e solar (curtailment) e intercâmbio internacional.

Gotchas (br_ons_dados_abertos.yml): id_subsistema tem espaço no fim desde 2026 (trim);
a linha 'SIN' do balanço já é o total (não somar com os subsistemas); restrição de eólica e
solar é de meia hora em MWmed (MWh = soma / 2) e a taxa de corte é
limitada / (gerada + limitada).

Da CCEE (br_ccee_dadosabertos): PLD médio por submercado, amplitude diária do PLD horário (desde
2021) e a parte do consumo no mercado livre. Do BCB: PTAX média do mês (preços em US$ no inglês).
Do SEEG: emissões anuais da geração de eletricidade.

Saída: sin.json — {meses: ['AAAA-MM'…], sub: {N|NE|S|SE|SIN: {serie: [valor por mês]}}, pais: {…},
acl: [%], usd: [R$/US$], emis: {anos, pub, tot} em Mt CO2e,
perfil: {jan, usd, SE|S|NE|N: {carga[24] MWmed, pld[24] R$/MWh, pond, media, caras, pico4, dias}}}."""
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

# CCEE: PLD médio mensal por submercado e, desde 2021 (PLD horário), a amplitude média do dia
# (máximo − mínimo das 24 horas, média dos dias do mês): é o valor que flexibilidade captura.
C = lambda t: pq(f"br_ccee_dadosabertos/{t}")
SUBM = "CASE SUBMERCADO WHEN 'SUDESTE' THEN 'SE' WHEN 'SUL' THEN 'S' WHEN 'NORDESTE' THEN 'NE' WHEN 'NORTE' THEN 'N' END"
pld = consulta(f"""SELECT {SUBM} s, printf('%04d-%02d', MES_REFERENCIA // 100, MES_REFERENCIA % 100) m, round(avg(PLD_MEDIA_MES), 1) pld
FROM {C('pld_media_mensal')} GROUP BY ALL""")
amp = consulta(f"""WITH h AS (SELECT DISTINCT MES_REFERENCIA m, SUBMERCADO, DIA, HORA, PLD_HORA p FROM {C('pld_horario')} WHERE MES_REFERENCIA >= 202101),
d AS (SELECT m, {SUBM} s, DIA, max(p) - min(p) a, count(*) n FROM h GROUP BY ALL HAVING n >= 23)
SELECT s, printf('%04d-%02d', m // 100, m % 100) m, round(avg(a), 1) amp FROM d GROUP BY ALL
-- mês com menos de 28 dias de PLD (o corrente) fica de fora: a média do painel e a do tour usam meses inteiros
HAVING count(*) >= 28""")
# mercado livre (ACL) como parte do consumo, mensal, Brasil
acl = consulta(f"""SELECT printf('%04d-%02d', MES_REFERENCIA // 100, MES_REFERENCIA % 100) m,
  round(100 * sum(CONSUMO_TOTAL_ACL) / sum(CONSUMO_TOTAL_ACL + CONSUMO_TOTAL_ACR), 1) acl
FROM {C('consumo_mensal_ambiente_comercializacao')} GROUP BY ALL""")
# curva do dia do mercado livre (consumidor livre + especial, CCEE consumo_horario_perfil_agente) e o PLD
# horário na mesma janela: os 12 últimos meses com consumo publicado. Agregado no beelink por submercado e
# hora; nada por carga sai daqui (a tabela traz nome e CNPJ de cada unidade). Hora 0 = 00h–01h nas duas.
jc = consulta(f"SELECT max(MES_REFERENCIA) m FROM {C('consumo_horario_perfil_agente')}")[0]["m"]
jc0 = (jc // 100 - 1) * 100 + jc % 100 + 1 if jc % 100 < 12 else (jc // 100) * 100 + 1
perfil_q = consulta(f"""WITH c AS (SELECT {SUBM} s, DATA d, PERIODO_COMERCIALIZACAO h, sum(CONSUMO_CARGA_AJUSTADO) mwh
    FROM {C('consumo_horario_perfil_agente')}
    WHERE MES_REFERENCIA BETWEEN {jc0} AND {jc} AND CLASSE_PERFIL_AGENTE IN ('Consumidor Livre', 'Consumidor Especial')
    GROUP BY ALL),
  p AS (SELECT DISTINCT {SUBM} s, make_date((MES_REFERENCIA // 100)::INT, (MES_REFERENCIA % 100)::INT, DIA::INT) d, HORA::INT h, PLD_HORA pld
    FROM {C('pld_horario')} WHERE MES_REFERENCIA BETWEEN {jc0} AND {jc})
SELECT c.s, c.d, c.h, c.mwh, p.pld FROM c JOIN p USING (s, d, h)""")
dias = {}
for r in perfil_q:
    dias.setdefault(r["s"], set()).add(r["d"])
perfil = {"jan": [jc0, jc]}
for k in ("SE", "S", "NE", "N"):
    rs = [r for r in perfil_q if r["s"] == k]
    nd = len(dias[k])
    car = [sum(r["mwh"] for r in rs if r["h"] == h) / nd for h in range(24)]
    prc = [sum(r["pld"] for r in rs if r["h"] == h) / len([r for r in rs if r["h"] == h]) for h in range(24)]
    tot = sum(r["mwh"] for r in rs)
    pond = sum(r["mwh"] * r["pld"] for r in rs) / tot            # o que o consumo livre pagaria ao PLD, hora a hora
    media = sum(r["pld"] for r in rs) / len(rs)                  # média simples das horas
    caras = sorted(range(24), key=lambda h: -prc[h])[:4]
    perfil[k] = {"carga": [round(x) for x in car], "pld": [round(x, 1) for x in prc], "pond": round(pond, 1),
                 "media": round(media, 1), "caras": sorted(caras), "pico4": round(100 * sum(car[h] for h in caras) / sum(car), 1), "dias": nd}
print(f"curva do mercado livre {jc0}–{jc}: " + "; ".join(
    f"{k} {sum(perfil[k]['carga']) / 24:,.0f} MWmed, PLD médio {perfil[k]['media']} e ponderado pelo consumo {perfil[k]['pond']}, "
    f"{perfil[k]['pico4']}% do consumo nas 4 horas mais caras {perfil[k]['caras']}" for k in ("SE", "S", "NE", "N")))
# dólar: média mensal da PTAX de venda (fechamento), para os preços em US$ na versão em inglês
usd = consulta(f"""SELECT strftime(data, '%Y-%m') m, round(avg(cotacao_venda), 4) usd
FROM {pq('br_bcb_ptax/cotacao_dolar_dia')} GROUP BY ALL""")
# emissões da geração de eletricidade (SEEG, coleção 14.0): gas '2' (GWP), tipo '2' (emissão),
# atividade 5 (geração de eletricidade); categoria '10' é o serviço público (gotchas do br_seeg_emissoes)
emis = consulta(f"""SELECT ano, round(sum(emissao_ar5) FILTER (WHERE categoria = '10') / 1e6, 2) pub, round(sum(emissao_ar5) / 1e6, 2) tot
FROM {pq('br_seeg_emissoes/municipio')} WHERE gas = '2' AND tipo = '2' AND atividade_economica = '5' AND ano >= 2000
GROUP BY ano ORDER BY ano""")
print(f"CCEE: {len(pld)} PLD submercado×mês, {len(amp)} amplitude, {len(acl)} mercado livre; PTAX {len(usd)} meses; SEEG {len(emis)} anos")

meses = sorted({r["m"] for r in bal})
ix = {m: i for i, m in enumerate(meses)}
CAMPOS = ["carga", "hid", "ter", "eol", "sol", "inter", "cmo", "ear", "eol_gwh", "eol_cortado", "sol_gwh", "sol_cortado", "pld", "amp"]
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
for r in pld + amp:
    if r["s"] in sub and r["m"] in ix:
        for c in ("pld", "amp"):
            if c in r:
                sub[r["s"]][c][ix[r["m"]]] = r[c]
livre = [None] * len(meses)
for r in acl:
    if r["m"] in ix:
        livre[ix[r["m"]]] = r["acl"]
dolar = [None] * len(meses)
for r in usd:
    if r["m"] in ix:
        dolar[ix[r["m"]]] = r["usd"]
pa = {}
for r in pais:
    if r["m"] in ix:
        pa.setdefault(r["p"].strip().title(), [None] * len(meses))[ix[r["m"]]] = r["mw"]

usd_perf = [dolar[ix[m]] for m in meses if jc0 <= int(m[:4]) * 100 + int(m[5:]) <= jc and dolar[ix[m]]]
perfil["usd"] = round(sum(usd_perf) / len(usd_perf), 4)
(S / "sin.json").write_text(json.dumps({"meses": meses, "sub": sub, "pais": pa, "acl": livre, "usd": dolar, "perfil": perfil,
    "emis": {"anos": [r["ano"] for r in emis], "pub": [r["pub"] for r in emis], "tot": [r["tot"] for r in emis]}}, separators=(",", ":")))
print(f"{len(meses)} meses ({meses[0]} → {meses[-1]}), {pouco} subsistema×mês incompletos fora; países: {list(pa)}")

# conferência: ano de 2025 no SIN (gotchas: eólica 111,07 TWh e corte 43,93 TWh em 2025; solar 31,72 e 19,12)
a = [i for i, m in enumerate(meses) if m.startswith("2025")]
s = sub["SIN"]
twh = lambda c: sum(s[c][i] or 0 for i in a) / 1e3
print(f"2025 SIN: carga média {sum(s['carga'][i] for i in a) / len(a):,.0f} MWmed; eólica {twh('eol_gwh'):.2f} TWh, cortado {twh('eol_cortado'):.2f}; "
      f"solar {twh('sol_gwh'):.2f}, cortado {twh('sol_cortado'):.2f}; EAR dez/2025 {s['ear'][ix['2025-12']]}%")

# conferência dos números do tour (out/2025–set/2026): amplitude média do PLD no Sudeste e mercado livre
# a mesma janela do painel: os 12 últimos meses inteiros de PLD horário
j = [i for i, v in enumerate(sub["SE"]["amp"]) if v is not None][-12:]
print(f"janela: {meses[j[0]]} a {meses[j[-1]]}")
se = [sub["SE"]["amp"][i] for i in j]
usd_amp = sum(sub["SE"]["amp"][i] / dolar[i] for i in j) / len(j)
print(f"amplitude SE em US$ (mês a mês): {usd_amp:.1f}")
lv = [livre[i] for i in j if livre[i] is not None]
dl = [dolar[i] for i in j if dolar[i] is not None]
print(f"amplitude média do PLD SE R$ {sum(se) / len(se):,.0f}/MWh ({len(se)} meses); mercado livre {sum(lv) / len(lv):.1f}%; dólar médio {sum(dl) / len(dl):.3f}")
print("emissões (Mt, serviço público):", {r["ano"]: r["pub"] for r in emis if r["ano"] >= 2019})
