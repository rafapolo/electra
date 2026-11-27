#!/usr/bin/env python3
"""Geração distribuída (telhado, micro e minigeração) agregada por município no beelink.
Nada por unidade consumidora sai do lake: nem CPF/CNPJ, nem titular, nem CEP.

Saída: gd.json — conferência: ~4,69 mi instalações, ~54,4 GW, ~5.568 municípios."""
import json
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
GD = pq("br_aneel_dadosabertos/empreendimento_geracao_distribuida")
SEDE = pq("br_geobr_mapas/sede_municipal")

# SigTipoGeracao nulo em 73 mil linhas (gotcha gd_com_fonte_e_titular_vazios): entra como "sem fonte"
rows = consulta(f"""
WITH g AS (SELECT CodMunicipioIbge::VARCHAR m, any_value(NomMunicipio) OVER (PARTITION BY CodMunicipioIbge) nome, SigUF uf,
                  coalesce(SigTipoGeracao, '?') t, DscClasseConsumo cl, SigAgente ag, MdaPotenciaInstaladaKW kw,
                  QtdUCRecebeCredito uc
           FROM {GD}),
s AS (SELECT id_municipio m, ST_Y(geometria) lat, ST_X(geometria) lon FROM {SEDE}
      QUALIFY row_number() OVER (PARTITION BY id_municipio ORDER BY ano DESC) = 1)
SELECT g.m, any_value(nome) nome, any_value(uf) uf, any_value(s.lat) lat, any_value(s.lon) lon,
       count(*) n, round(sum(kw)) kw, sum(uc) uc,
       round(sum(kw) FILTER (WHERE t = 'UFV')) solar,
       count(*) FILTER (WHERE cl = 'Residencial') res,
       round(sum(kw) FILTER (WHERE cl = 'Residencial')) kwres,
       count(*) FILTER (WHERE cl IN ('Comercial', 'Industrial')) ci,
       round(sum(kw) FILTER (WHERE cl IN ('Comercial', 'Industrial'))) kwci,
       mode(ag) ag
FROM g LEFT JOIN s USING (m) GROUP BY g.m""", timeout=1200)
print(f"{len(rows)} municípios, {sum(r['n'] for r in rows):,} instalações, {sum(r['kw'] or 0 for r in rows) / 1e6:.2f} GW")
sem = [r for r in rows if r["lat"] is None]
print(f"C&I (comercial + industrial): {sum(r['ci'] for r in rows):,} instalações, {sum(r['kwci'] or 0 for r in rows) / 1e6:.2f} GW")
print(f"sem sede: {len(sem)} ({sum(r['n'] for r in sem)} instalações)", [r["nome"] for r in sem[:5]])

# A data de conexão não está na tabela (DthAtualizaCadastralEmpreend é a última atualização do
# cadastro, não a ligação): por isso a página não mostra crescimento da GD no tempo.
col = {k: [] for k in ("m", "nome", "uf", "lat", "lon", "n", "kw", "uc", "solar", "res", "kwres", "ci", "kwci", "ag")}
for r in rows:
    if r["lat"] is None:
        continue
    for k in col:
        col[k].append(round(r[k], 4) if k in ("lat", "lon") else r[k])
col["data"] = consulta(f"SELECT max(DatGeracaoConjuntoDados)::VARCHAR d FROM {GD}")[0]["d"]
(S / "gd.json").write_text(json.dumps(col, ensure_ascii=False, separators=(",", ":")))
print(f"gd.json: {len(col['m'])} municípios, {(S / 'gd.json').stat().st_size / 1e3:.0f} KB")
