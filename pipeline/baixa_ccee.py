#!/usr/bin/env python3
"""Ficha da usina com o que a CCEE e o SEEG sabem dela, pelo CEG (14 primeiros caracteres
alfanuméricos, como no resto do pipeline):

  gf     garantia física, MWmed, média dos últimos 12 meses (parcela_usina_montante_mensal,
         soma das parcelas da usina em cada mês)
  cvu    custo variável unitário da térmica, R$/MWh, último mês informado (CVU estrutural dos
         contratos de leilão; parcela → CEG pelo COD_PARCELA_USINA)
  lei    leilões com receita acima de R$ 100 mil nos últimos 12 meses (nomes) e a soma, R$
  ccc    sistemas isolados e CCC (ccc_ctg_usina): geração (MWh), custo total (R$) e R$/MWh nos
         últimos 12 meses com geração
  emi    emissão estimada, kt CO2e, no último ano do SEEG: geração ONS da usina no ano × fator do
         município (emissão de serviço público do SEEG ÷ geração fóssil ONS das usinas do
         município). Só onde o fator dá entre 0,2 e 1,6 t/MWh (gás a carvão); conferido em
         tasks/proximas-camadas.md (correlação 0,99 por ano e 0,91 por município).

Os valores em R$ vão como estão; a página converte para US$ no inglês pela PTAX média dos mesmos
12 meses (`usd12`). Saída: ccee_usinas.json — {usd12, ano_emi, u: {ceg14: {...}}}."""
import json
import re
from collections import defaultdict
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
C = lambda t: pq(f"br_ccee_dadosabertos/{t}")
CEG = "left(regexp_replace(upper(CEG), '[^A-Z0-9]', '', 'g'), 14)"
ceg14 = lambda c: re.sub(r"[^A-Za-z0-9]", "", c or "").upper()[:14]

ult = consulta(f"SELECT max(MES_REFERENCIA) m FROM {C('parcela_usina_montante_mensal')}")[0]["m"]
ini = (ult // 100 - 1) * 100 + ult % 100 + 1 if ult % 100 < 12 else (ult // 100) * 100 + 1  # 12 meses até `ult`
print(f"janela da CCEE: {ini} a {ult}")

gf = consulta(f"""WITH m AS (SELECT {CEG} c, MES_REFERENCIA, sum(GARANTIA_FISICA) g FROM {C('parcela_usina_montante_mensal')}
  WHERE MES_REFERENCIA BETWEEN {ini} AND {ult} AND CEG IS NOT NULL GROUP BY ALL)
SELECT c, round(avg(g), 1) gf FROM m GROUP BY c HAVING avg(g) > 0""")
cvu = consulta(f"""WITH p AS (SELECT DISTINCT COD_PARCELA_USINA cod, {CEG} c FROM {C('parcela_usina_montante_mensal')} WHERE CEG IS NOT NULL),
v AS (SELECT CODIGO_PARCELA_USINA::VARCHAR cod, MES_REFERENCIA m, avg(CVU_ESTRUTURAL) cvu FROM {C('custo_variavel_unitario_estrutural')}
  WHERE CVU_ESTRUTURAL > 0 GROUP BY ALL)
SELECT p.c, round(arg_max(v.cvu, v.m), 2) cvu, max(v.m) m FROM v JOIN p USING (cod) GROUP BY p.c""")
# só contratos vivos na janela: contrato encerrado deixa ajustes de centavos (Candiota III,
# 1º Leilão de Energia Nova, produto 2010-15: R$ 11 em mai/2026)
lei = consulta(f"""WITH r AS (SELECT {CEG} c, LEILAO, sum(RECEITA_VENDA) rec FROM {C('disponibilidade_leilao_receita')}
  WHERE CEG IS NOT NULL AND MES_REFERENCIA BETWEEN {ini} AND {ult} GROUP BY ALL HAVING sum(RECEITA_VENDA) > 1e5)
SELECT c, list(LEILAO ORDER BY rec DESC) nomes, round(sum(rec)) rec FROM r GROUP BY c""")
uc = consulta(f"SELECT max(COMPETENCIA) m FROM {C('ccc_ctg_usina')} WHERE GERACAO > 0")[0]["m"]
uci = (uc // 100 - 1) * 100 + uc % 100 + 1 if uc % 100 < 12 else (uc // 100) * 100 + 1
ccc = consulta(f"""SELECT {CEG} c, any_value(SISTEMA) sis, round(sum(GERACAO)) mwh, round(sum(CTG)) rs
FROM {C('ccc_ctg_usina')} WHERE COMPETENCIA BETWEEN {uci} AND {uc} AND GERACAO > 0 GROUP BY 1""")
usd12 = consulta(f"""SELECT round(avg(cotacao_venda), 4) u FROM {pq('br_bcb_ptax/cotacao_dolar_dia')}
WHERE strftime(data, '%Y%m')::INT BETWEEN {ini} AND {ult}""")[0]["u"]
print(f"garantia física {len(gf)}, CVU {len(cvu)}, leilão {len(lei)}, CCC {len(ccc)} ({uci}–{uc}); dólar médio {usd12}")

# emissão estimada: fator por município no último ano do SEEG
u = json.loads((S / "usinas.json").read_text())
g = json.loads((S / "geracao.json").read_text())
gd = json.loads((S / "gd.json").read_text())
cls = [c[0] for c in u["classes"]]
FOS = {"GAS", "OLEO", "CARV", "OUT"}
norm = lambda s: re.sub(r"[^a-z0-9]", "", __import__("unicodedata").normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
mun_id = {(norm(n), uf): m for m, n, uf in zip(gd["m"], gd["nome"], gd["uf"])}
ano = consulta(f"SELECT max(ano) a FROM {pq('br_seeg_emissoes/municipio')}")[0]["a"]
seeg = {r["m"]: r["t"] for r in consulta(f"""SELECT id_municipio m, sum(emissao_ar5) t FROM {pq('br_seeg_emissoes/municipio')}
WHERE gas = '2' AND tipo = '2' AND atividade_economica = '5' AND categoria = '10' AND ano = {ano} GROUP BY 1 HAVING t > 0""")}


def mwh_ano(k, a):
    if k not in g:
        return 0.0
    m0, v = g[k]
    y, mm = int(m0[:4]), int(m0[5:7]) - 1
    return sum((x or 0) * 730.5 for j, x in enumerate(v) if y + (mm + j) // 12 == a)


fos = {}
for i, c in enumerate(u["ceg"]):
    if u["ap"][i] == 2 or cls[u["c"][i]] not in FOS:
        continue
    nm, _, uf = (u["mun"][i] or "").split(", ")[0].rpartition(" - ")
    m = mun_id.get((norm(nm), uf))
    if m:
        fos[ceg14(c)] = (m, mwh_ano(ceg14(c), ano))
ger_mun = defaultdict(float)
for m, mwh in fos.values():
    ger_mun[m] += mwh
emi, fora = {}, 0
for k, (m, mwh) in fos.items():
    if mwh <= 0 or m not in seeg or not ger_mun[m]:
        continue
    fator = seeg[m] / ger_mun[m]          # t CO2e por MWh no município
    if 0.2 <= fator <= 1.6:
        emi[k] = (round(mwh * fator / 1e3, 1), round(fator, 2))
    else:
        fora += 1
print(f"emissão estimada ({ano}): {len(emi)} usinas, {sum(e[0] for e in emi.values()) / 1e3:.1f} Mt; "
      f"{fora} fora da faixa de fator; SEEG serviço público {sum(seeg.values()) / 1e6:.1f} Mt")

out = defaultdict(dict)
for r in gf:
    out[r["c"]]["gf"] = r["gf"]
for r in cvu:
    out[r["c"]]["cvu"] = r["cvu"]
for r in lei:
    out[r["c"]]["lei"] = [r["nomes"][:4], r["rec"]]
for r in ccc:
    out[r["c"]]["ccc"] = [r["sis"], r["mwh"], r["rs"]]
for k, (kt, f) in emi.items():
    out[k]["emi"] = [kt, f]
na_pagina = {ceg14(c) for c in u["ceg"]}
casa = {k: v for k, v in out.items() if k in na_pagina}
print(f"{len(out)} CEG com dado da CCEE/SEEG, {len(casa)} casam com usina do mapa "
      f"(gf {sum('gf' in v for v in casa.values())}, cvu {sum('cvu' in v for v in casa.values())}, "
      f"leilão {sum('lei' in v for v in casa.values())}, ccc {sum('ccc' in v for v in casa.values())}, emissão {sum('emi' in v for v in casa.values())})")
(S / "ccee_usinas.json").write_text(json.dumps({"usd12": usd12, "ano_emi": ano, "jan": [ini, ult], "jan_ccc": [uci, uc], "u": casa},
                                               ensure_ascii=False, separators=(",", ":")))
