#!/usr/bin/env python3
"""Distribuidora de cada município (a dominante pela GD, `gd.json` `ag`) com a tarifa em vigor e a
continuidade do fornecimento. É aproximação: o município pode ter mais de uma distribuidora, e a área
de concessão certa vem com a BDGD (tasks/etl-datasets.md).

  tarifa  tarifas_homologadas, Tarifa de Aplicação, DscDetalhe 'Não se aplica', R$/MWh, TUSD + TE, em
          vigor hoje (a mais recente por posto; se a revisão venceu e a nova não saiu, a última, com `ate`): A4 Verde (média tensão, comércio e
          indústria) ponta e fora ponta; B3 Branca ponta, intermediário e fora ponta; B3 Convencional.
          A diferença ponta − fora ponta é o que deslocar carga economiza.
  dec/fec indicadores_continuidade, último ano inteiro: soma dos 12 meses da média ponderada por NumCon
          (gotcha dec_fec_mensal_e_ponderado), horas e vezes por consumidor no ano.

O casamento é pelo CNPJ (o nome muda com fusão: RGE SUL → RGE, CPFL JAGUARI → CPFL Santa Cruz).
Valores em R$; a página converte para US$ no inglês pela PTAX média dos 12 meses (`usd12`).
Saída: distribuidoras.json — {usd12, vig, ano, br: {dec, fec}, d: {sigla_gd: {...}}}."""
import datetime as dt
import json
from collections import Counter
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
A = lambda t: pq(f"br_aneel_dadosabertos/{t}")
hoje = dt.date.today().isoformat()
num = lambda c: f"lpad(regexp_replace({c}::VARCHAR, '[^0-9]', '', 'g'), 14, '0')"

gd = json.loads((S / "gd.json").read_text())
siglas = Counter(a for a in gd["ag"] if a)
cnpj_de = {}
for r in consulta(f"""SELECT SigAgente s, {num('NumCNPJDistribuidora')} c, count(*) n FROM {A('empreendimento_geracao_distribuida')}
  WHERE SigAgente IS NOT NULL GROUP BY ALL"""):
    if r["s"] in siglas and r["n"] > cnpj_de.get(r["s"], ("", 0))[1]:
        cnpj_de[r["s"]] = (r["c"], r["n"])
cnpj_de = {s: c for s, (c, _) in cnpj_de.items()}

tar = consulta(f"""WITH t AS (SELECT DISTINCT {num('NumCNPJDistribuidora')} c, trim(SigAgente) s, DscSubGrupo g, DscModalidadeTarifaria mo,
    NomPostoTarifario po, DatInicioVigencia ini, DatFimVigencia fim, VlrTUSD + VlrTE v
  FROM {A('tarifas_homologadas')}
  WHERE DatInicioVigencia <= DATE '{hoje}' AND DscBaseTarifaria = 'Tarifa de Aplicação'
    AND DscDetalhe = 'Não se aplica' AND DscUnidadeTerciaria = 'MWh' AND DscClasse = 'Não se aplica'
    AND ((DscSubGrupo = 'A4' AND DscModalidadeTarifaria = 'Verde') OR (DscSubGrupo = 'B3' AND DscModalidadeTarifaria IN ('Branca', 'Convencional'))))
SELECT c, any_value(s) s, g, mo, po, round(arg_max(v, ini), 2) v, max(ini) ini, arg_max(fim, ini) fim FROM t GROUP BY c, g, mo, po""")
CHAVE = {("A4", "Verde", "Ponta"): "a4p", ("A4", "Verde", "Fora ponta"): "a4f", ("B3", "Branca", "Ponta"): "b3p",
         ("B3", "Branca", "Intermediário"): "b3i", ("B3", "Branca", "Fora ponta"): "b3f", ("B3", "Convencional", "Não se aplica"): "b3c"}
por_cnpj = {}
for r in tar:
    k = CHAVE.get((r["g"], r["mo"], r["po"]))
    if k:
        d = por_cnpj.setdefault(r["c"], {"nome": r["s"]})
        d[k] = r["v"]
        d["desde"] = max(d.get("desde", ""), r["ini"])
        if r["fim"] < hoje:          # revisão vencida e a nova ainda não publicada (CEEE-D em nov/2026): vale a última
            d["ate"] = r["fim"]

ano = consulta(f"""SELECT max(AnoIndice) a FROM {A('indicadores_continuidade')} WHERE SigIndicador = 'DEC'
  GROUP BY AnoIndice HAVING count(DISTINCT NumPeriodoIndice) >= 12 ORDER BY a DESC LIMIT 1""")[0]["a"]
CONT = f"""WITH x AS (SELECT DISTINCT {num('NumCNPJ')} c, IdeConjUndConsumidoras j, NumPeriodoIndice p, SigIndicador i, VlrIndiceEnviado v
    FROM {A('indicadores_continuidade')} WHERE AnoIndice = {ano} AND NumPeriodoIndice BETWEEN 1 AND 12 AND SigIndicador IN ('DEC', 'FEC', 'NumCon')),
  w AS (SELECT c, j, p, max(v) FILTER (i = 'DEC') dec, max(v) FILTER (i = 'FEC') fec, max(v) FILTER (i = 'NumCon') n FROM x GROUP BY ALL
    HAVING n > 0),
  -- DEC e FEC à parte: a ELEKTRO de 2025 tem os 12 meses de DEC e só 11 de FEC
  m AS (SELECT {{g}} c, p, sum(dec * n) FILTER (dec IS NOT NULL) / sum(n) FILTER (dec IS NOT NULL) dec,
    sum(fec * n) FILTER (fec IS NOT NULL) / sum(n) FILTER (fec IS NOT NULL) fec, sum(n) n FROM w GROUP BY ALL)
SELECT c, round(sum(dec), 2) dec, round(sum(fec), 2) fec, round(avg(n)) con, count(dec) md, count(fec) mf FROM m GROUP BY c"""
cont = {r["c"]: r for r in consulta(CONT.format(g="c"))}
br = consulta(CONT.format(g="'BR'"))[0]
usd12 = consulta(f"""SELECT round(avg(cotacao_venda), 4) u FROM {pq('br_bcb_ptax/cotacao_dolar_dia')}
  WHERE data > DATE '{hoje}' - INTERVAL 365 DAY""")[0]["u"]

out, sem_t, sem_c = {}, [], []
for s, n in siglas.most_common():
    c = cnpj_de.get(s)
    d = {}
    if c in por_cnpj:
        d.update(por_cnpj[c])
    else:
        sem_t.append((s, n))
    k = cont.get(c, {})
    if k.get("md") == 12:
        d.update(dec=k["dec"], con=k["con"])
    if k.get("mf") == 12:
        d["fec"] = k["fec"]
    if k.get("md") != 12 or k.get("mf") != 12:      # ano incompleto não vira número anual
        sem_c.append((s, n, k.get("md"), k.get("mf")))
    if d:
        out[s] = d
vencidas = [(s, v["ate"]) for s, v in out.items() if "ate" in v]
print(f"{len(siglas)} distribuidoras na GD ({sum(siglas.values())} municípios); tarifa para {len(siglas) - len(sem_t)} "
      f"(faltam {sem_t}; vencidas, com a última: {vencidas}); DEC/FEC {ano} completos para {len(siglas) - len(sem_c)} "
      f"(incompletos ou ausentes, meses DEC/FEC: {sem_c})")
print(f"Brasil {ano}: DEC {br['dec']} h, FEC {br['fec']} vezes, {br['con']:,.0f} consumidores; dólar 12 meses {usd12}")
a4 = [(v["a4p"], v["a4f"]) for v in out.values() if "a4p" in v and "a4f" in v]
print(f"A4 Verde: ponta / fora ponta, mediana {sorted(p / f for p, f in a4)[len(a4) // 2]:.1f}×")
(S / "distribuidoras.json").write_text(json.dumps({"usd12": usd12, "vig": hoje, "ano": ano, "br": {"dec": br["dec"], "fec": br["fec"]}, "d": out},
                                                   ensure_ascii=False, separators=(",", ":")))
