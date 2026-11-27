#!/usr/bin/env python3
"""Geração verificada pelo ONS, por usina e mês (MWmed), agregada no beelink a partir da
série horária geracao_usina_2_ho (2000 → hoje). A chave com o SIGA é o CEG normalizado:
letras e dígitos, 14 primeiros (gotchas ceg_chave_com_siga e capacidade_geracao_ceg_com_zero).

Os "conjuntos de usinas" do ONS (parques eólicos e solares despachados juntos, pequenas
usinas, MMGD) vêm com ceg '-' e não casam com usina nenhuma do SIGA: ficam fora da ficha.

Saída: geracao.json — {ceg14: [mês inicial 'AAAA-MM', [MWmed por mês, null onde faltou]]}."""
import json
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
G = pq("br_ons_dados_abertos/geracao_usina_2_ho")

rows = consulta(f"""
WITH h AS (
  SELECT left(regexp_replace(upper(ceg), '[^A-Z0-9]', '', 'g'), 14) c, date_trunc('month', din_instante) m,
         din_instante t, sum(val_geracao) g          -- uma usina pode vir em mais de uma linha por hora
  FROM {G} WHERE ceg IS NOT NULL AND ceg NOT IN ('-', '') GROUP BY ALL)
SELECT c, strftime(m, '%Y-%m') m, round(avg(g), 1) mw, count(*) horas
FROM h GROUP BY ALL ORDER BY c, m""", timeout=1800)
print(f"{len(rows)} usina×mês, {len({r['c'] for r in rows})} CEG")

ceg_siga = set(json.loads((S / "usinas.json").read_text())["ceg"])
ceg_siga = {"".join(ch for ch in c.upper() if ch.isalnum())[:14] for c in ceg_siga}


def meses(a, b):
    y, m = map(int, a.split("-"))
    while f"{y:04d}-{m:02d}" <= b:
        yield f"{y:04d}-{m:02d}"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


por = {}
for r in rows:
    por.setdefault(r["c"], {})[r["m"]] = r["mw"] if r["horas"] >= 24 * 20 else None  # mês com < 20 dias não conta
saida = {}
for c, d in por.items():
    ks = sorted(d)
    serie = [d.get(m) for m in meses(ks[0], ks[-1])]
    while serie and serie[-1] is None:
        serie.pop()
    if any(v for v in serie):
        saida[c] = [ks[0], serie]
casa = sum(c in ceg_siga for c in saida)
print(f"{len(saida)} CEG com série; {casa} casam com usina em operação do SIGA ({100 * casa / len(saida):.1f}%)")
fora = sorted(set(saida) - ceg_siga)
print("sem usina no SIGA:", fora[:12])
(S / "geracao.json").write_text(json.dumps(saida, separators=(",", ":")))
print(f"geracao.json: {(S / 'geracao.json').stat().st_size / 1e3:.0f} KB")
