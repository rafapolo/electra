# Electra’s next layers

Opened on 2026-11-27, when v1 closed (`done/platform-v1.md` has the measured counts and coverage).
This file holds only what was left off the map. Collecting new data (BDGD, ANEEL CKAN packages,
CCEE) is in `etl-datasets.md`; this is what to do with what is already in the lake or will arrive
there.

## Distribution (the third of the plan that did not make v1)

- [ ] **DEC/FEC per consumer set** (15,050 sets, 2000–2026, `br_aneel_dadosabertos.indicadores_continuidade`):
  depends on the BDGD `CONJ` polygons (`etl-datasets.md`). Read the gotcha
  `dec_fec_mensal_e_ponderado` first: the yearly figure is the sum of 12 months weighted by `NumCon`.
- [x] **Tariffs** of the distributors (`tarifas_homologadas`; gotcha
  `tarifas_duas_bases_e_duas_unidades`), done on 2026-11-28 with the fallback: municipality →
  dominant distributor by distributed generation, matched by CNPJ; all 82 utilities of the GD
  table, CEEE-D and DMED with the previous review (expired 2026-11-21, the new one not out yet).
  The exact concession area comes with BDGD.
- [x] **DEC/FEC per distributor** (2026-11-28): 2025, the sum of 12 months weighted by `NumCon`,
  on the municipality card; Brazil 9.33 h and 4.69 outages. 78 of 82 have a full year (ELEKTRO has
  11 months of FEC; three co-ops 10–11 months).
- [x] **Free-market daily curve** (2026-11-28): CCEE `consumo_horario_perfil_agente` (free + special
  consumers) by submarket and hour against the hourly PLD, panel chart `g10` and the `preco-hora`
  scene: in the Southeast the 6 pm PLD is 3.0× midday and free-market load only 8% lower.
- [ ] **Luz para Todos** (3.88 million homes, 5,438 municipalities, 2004–2026): already joins on
  `id_municipio`; a municipality layer like distributed generation.
- [ ] **Consumption per municipality** (today only per state, from MME): ANEEL’s SAMP per
  distributor (see `etl-datasets.md`).

## Grid and plants

- [ ] Transformers (1,834, 471 GVA) and reactive control (1,521) appear only as totals on the
  substation card: decide whether they become a layer.
- [ ] ONS × EPE substations (`subestacoes_existente`) by name + distance; v1 uses only ONS.
- [ ] Wind farms (`eol_poligonos_parque`) and the 16,993 turbines at high zoom.
- [ ] The 7 ONS CEGs that do not match SIGA; 91 of the 531 with an hourly series are not in
  operation in SIGA.
- [ ] CEG key with SIGEL and EPE (gotcha `ceg_chave_com_siga`).
- [ ] Distributed generation by 5-digit postcode (CNEFE centroid, 95% match) at high zoom, never a
  point per consumer unit.
- [ ] Distributed generation → substation by `NomSubEstacao` (only 2,938 have coordinates).
- [ ] Access requests (generator, distributor, consumer) → substation: measure the name match.
- [ ] Load interruptions (8,389): find the substation in the text; otherwise by state.
- [ ] Bridges with rios-do-brasil: the 162 SIN reservoirs and the dams of the large hydro plants.

## Emissions from generation (SEEG × map, checked on 2026-11-27)

`br_seeg_emissoes.municipio` (collection 14.0), filtered to `gas='2'`, `tipo='2'`,
`atividade_economica='5'` (electricity generation), `emissao_ar5`; category `'10'` is the public
service (the rest of the filter is fuel production and industrial and commercial
self-generation). Read the gotcha `gas_gtp_e_gwp_repetem_inventario` first.

- **Year:** public service × fossil generation of the plants on the map (ONS series from
  `geracao.json`, classes GAS/OLEO/CARV/OUT): correlation 0.991 over 2015–2024, a stable factor of
  0.57 to 0.67 t CO₂e/MWh. 2021 (drought) 57.6 Mt / 96.5 TWh; 2022 21.6 Mt / 33.2 TWh; 2024
  26.2 Mt / 42.0 TWh. 2025 gives 0.57 (the collection may be preliminary).
- **Municipality (2024):** 117 municipalities emit in SEEG; 96 have a fossil plant on the map and
  account for 99.8% of the 26.2 Mt (the other 21: 0.06 Mt). Correlation 0.91 with ONS generation
  and 0.56 with capacity. Factors: Candiota 1.44 (coal), Capivari de Baixo/Jorge Lacerda 0.95,
  Manaus 0.56, Santo Antônio dos Lopes 0.53, Macaé/Duque de Caxias/Pecém/Açu 0.34–0.41 (gas).
- **Differences explained:** 585 municipalities with fossil plants on the map (6.3 GW) and no
  public-service emissions are industrial self-generation (Barcarena, Volta Redonda, Serra: SEEG
  puts them under "Industrial") or idle thermal plants (Uruguaiana 640 MW and Porto Velho 355 MW
  with 0 TWh in 2024). Isolated systems (Cruzeiro do Sul, 172 kt) emit in SEEG but have no ONS
  series.

Uses (done on 2026-11-28, with the spot price and CCEE plant data):

- [x] Plant card: estimated emissions (ONS generation × the municipality’s SEEG factor) and t/MWh.
- [x] System panel: yearly emissions series next to thermal generation.
- [x] Tour: the 2021 drought in emissions (33.0 → 57.6 Mt from 2020 to 2021), together with
  curtailment and price risk.
