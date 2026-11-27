# Brazil’s electricity platform — Electra (sister of rios-do-brasil)

Opened on 2026-11-27, on request. **Closed on 2026-11-27 with v1 live** (https://rafapolo.github.io/electra/);
the items still open below moved to `../next-layers.md` and `../etl-datasets.md`.
**v1 was built the same day** (`index.html`, 1.5 MB, already with the SIN series; see
"v1 — done on 2026-11-27" below); the rest of the plan stays open. The counts below were measured
on the beelink on 2026-11-27 (`_rodado_metadata` + `count(*)`, `-readonly`).

## The idea

A self-contained page in the mould of `../rios-do-brasil` (a single HTML file, data embedded as
gzip+base64, vendored MapLibre, opens from `file://`, a Python pipeline that reads from the
beelink), but about the power system: **where the power comes from, where it flows and where it
arrives**.

- **Map**: plants (by source and capacity), distributed generation per municipality,
  transmission lines (by voltage) and the substations/transformers of the core grid, plus planned
  projects.
- **Card** for each plant, line, substation and municipality (the side panel of rios).
- **Series**: hourly generation per plant since 2000, load, reservoirs (EAR/ENA), marginal cost,
  wind and solar curtailment, exchange with other countries.
- **Distribution**: DEC/FEC per consumer set and distributor, tariffs, Luz para Todos.
- **Tour** with facts checked two ways, like the `design/tour.md` of rios.

## v1 — done on 2026-11-27

Scope: the suggestion from step 1 (map of plants + lines + substations, plant card with the ONS
series, distributed generation per municipality), plus EPE’s planned projects. Pipeline in
`pipeline/`, measured as follows:

| Script | Output | Measured |
|---|---|---|
| `baixa_usinas.py` | `usinas.json` | 22,826 CodCEG in operation (22,829 rows, 3 duplicated CEGs), 220.90 GW; 396 placed at the municipal seat (`ap=1`), 1 with no location |
| · individual systems | same, `ap=2` | **16,033 records ≤ 10 kW from a distributor under the "(REG)" regime** — panels on isolated homes (13.1k Equatorial PA, 2.9k Energisa MS), 16.8 MW. SIGA carries the resident’s name and the home’s coordinates: they become 61 records per municipality and source, without names (16,003 UFV, 14 UTE, 10 CGH, 6 EOL). A plant ≤ 100 kW whose owner has no company marker is shown without the owner (48). Of the "22.8k plants", only **6,792** are actual plants |
| `baixa_rede.py` | `rede.json` | 1,875 active ONS lines, 196,932 km; EPE route matched to ONS in 1,805 / 2,243 (975 by name, 830 by endpoints within 10 km of the from/to substation); **96.3% of ONS lines get a route**; 433 planned, 33,782 km from the geometry |
| · substations | same | 907 `id_subestacao` with coordinates (900 names); 1,832 / 1,834 transformers matched by name + state, 471 GVA; 179 planned substations |
| `baixa_geracao.py` | `geracao.json` | 638 CEGs in the hourly series (the rest are "sets", `ceg='-'`, 24 million rows); 531 with a series, 440 match a SIGA plant in operation |
| `baixa_gd.py` | `gd.json` | 4,692,466 installations, 54.38 GW, 5,568 municipalities (7 with no seat in geobr, 791 installations) |
| `baixa_sin.py` | `sin.json` | 323 months (2000-01 → 2026-11) × N, NE, S, SE, SIN: load and generation by source, EAR (last day of the month), CMO (mean of the weeks), wind and solar curtailment, exchange with Argentina, Uruguay and Paraguay. 2025 check: wind 111.07 TWh with 43.93 curtailed, solar 31.72 and 19.12 (they match the gotcha), mean load 79,668 MWavg |

"System operation" panel (button in the side panel, or `?sistema=1`): five monthly charts per
subsystem and window (since 2000, 10 years, 3 years). Over the last 12 months curtailment was 26%
of wind and 41% of solar in the SIN, almost all of it in the Northeast.

On the page: capacity factor for the last 12 months on the card; where the series exceeds the
ANEEL capacity by 10% (Itaipu: ONS measures 14 GW, ANEEL 7 GW) the card warns and does not compute
the factor. Distributed generation has no connection date (`DthAtualizaCadastralEmpreend` is a
registry update), so there is no growth over time.

## What we have (2026-11-27)

### Entities

| What | How many | Size | Table |
|---|---:|---|---|
| Plants in operation (ANEEL register) | 22,829 | 220.8 GW inspected | `br_aneel_dadosabertos.siga_empreendimentos_geracao` |
| · large hydro (UHE) | 216 | 103.2 GW | same, `SigTipoGeracao` |
| · thermal (UTE) | 2,996 | 49.9 GW | same |
| · wind (EOL) | 1,138 | 34.9 GW | same |
| · utility-scale solar (UFV) | 17,328 | 23.8 GW | same |
| · small hydro (PCH) | 433 | 6.1 GW | same |
| · nuclear (UTN) | 2 | 2.0 GW | same |
| · mini hydro (CGH) | 716 | 0.9 GW | same |
| Plants under construction / not started | 142 / 2,075 | — | same, `DscFaseUsina` |
| Distributed generation (rooftop etc.) | 4.69 million | 54.4 GW, 5,568 municipalities, 103 distributors | `br_aneel_dadosabertos.empreendimento_geracao_distribuida` |
| Wind turbines with coordinates | 16,993 | — | `br_aneel_sigel.eol_aerogeradores` |
| Plants operated by ONS (active CEGs) | 1,995 | — | `br_ons_dados_abertos.capacidade_geracao` |
| Plants with hourly generation in 2025+ | 434 | series from 2000-01-01 to 2026-11-21 | `br_ons_dados_abertos.geracao_usina_2_ho` |
| Active transmission lines (core grid) | 1,875 | 196,932 km | `br_ons_dados_abertos.linha_transmissao` |
| Transmission lines with geometry | 2,243 existing + 433 planned | planned ~33,800 km from the geometry (see gotcha) | `br_epe_webmap.linhas_transmissao_*` |
| Substations | 909 distinct (ONS) · 927 existing + 179 planned (EPE) | — | `br_ons_dados_abertos.subestacao`, `br_epe_webmap.subestacoes_*` |
| Active transformers (core grid) | 1,834 | 471,442 MVA | `br_ons_dados_abertos.capacidade_transformacao` |
| Active reactive-control equipment | 1,521 | 145,820 Mvar | `br_ons_dados_abertos.equipamento_controle_reativo` |
| SIN reservoirs | 162 | — | `br_ons_dados_abertos.reservatorio` |
| Recorded load interruptions | 8,389 | — | `br_ons_dados_abertos.interrupcao_carga` |
| Consumer sets with DEC/FEC | 15,050 | 117 distributors, 2000–2026 | `br_aneel_dadosabertos.indicadores_continuidade` |
| Distributors with an approved tariff | 116 | — | `br_aneel_dadosabertos.tarifas_homologadas` |
| Homes connected by Luz para Todos | 3.88 million | 5,438 municipalities, 2004–2026 | `br_mme_luz_para_todos.domicilios_atendidos` |
| Solar irradiation points (grid) | 72,207 × 4 types | — | `br_epe_webmap.irradiacao_*` |
| Offshore wind: projects / met masts | 68 / 657 | — | `br_epe_webmap` |
| Hydrogen projects | 31 | — | `br_epe_webmap.h2_projetos` |

Checks: the 220.8 GW match the gotcha `siga_potencia_outorgada_inclui_nao_construido` (221 GW);
197,000 km of core grid and ~55 GW of distributed generation are in the sector’s known order of
magnitude. The per-plant generation series does not cover the 22.8k plants: only those dispatched
by ONS.

### Tables per dataset

| Dataset | Tables | Rows | What it has |
|---|---:|---:|---|
| `br_ons_dados_abertos` | 93 | ~670 million | SIN operation: generation, load, reservoirs, CMO, exchange, curtailment, core-grid register, reliability indicators |
| `br_ons_avaliacao_operacao` | 6 | ~90 million | generation per plant, EAR/ENA, thermal dispatch, wind restriction |
| `br_ons_estimativa_custos` | 5 | ~1.4 million | balance per subsystem, weekly and half-hourly CMO, CVU |
| `br_aneel_dadosabertos` | 8 | ~41 million | SIGA, distributed generation, DEC/FEC (+ compensations), tariffs |
| `br_aneel_sigel` | 17 | ~67,000 | plants and turbines with geometry, ONS lines and substations (name only) |
| `br_epe_webmap` | 53 | ~0.3 million | existing × planned, offshore, irradiation, H2; also gas and fuels |
| `br_mme_consumo_energia_eletrica` | 1 | 38,880 | consumption per state |
| `br_mme_luz_para_todos` | 2 | ~0.6 million | homes served and funds |

Full list with rows and MB: `~/rodado/_rodado_metadata` filtered to these datasets.

## Geolocating everything (measured on 2026-11-27)

Since the platform is a map, every entity needs a point, line or polygon. There is data for almost
everything; what is missing is the matching.

| Entity | How to locate | Measured coverage | To do |
|---|---|---:|---|
| Plants (SIGA, in operation) | their own `NumCoordN/EEmpreendimento` | 22,430 / 22,829 (98.3%) | [x] done in v1: 398 at the municipal seat, 1 with no matched municipality. It was: 399 without a valid coordinate (364 UFV, 18 UTE, 15 CGH, 2 EOL): SIGEL covers only 4 by CEG; fall back to the municipality centroid (`DscMuninicpios`), marked as approximate |
| Plants (SIGEL / EPE) | their own geometry | 100% | [ ] use the wind-farm polygon (`eol_poligonos_parque`) and the turbines (16,993) at high zoom |
| ONS plants (hourly series) | CEG → SIGA | 1,988 / 1,995 CEGs (99.6%) | [ ] look at the 7 that do not match; in the hourly series it is 440 / 531 (the others are decommissioned or not in operation in SIGA) |
| Distributed generation (4.69 million) | IBGE municipality (100%) or **5-digit postcode** (ANEEL masks the last 3: `65430***`) → centroid of the CNEFE addresses with that prefix | municipality 100%; postcode-5 matches 4,455,891 / 4,692,466 (95.0%; 73.6k without a postcode) | [ ] a `cep5 → centroid` table from `br_ibge_cnefe.enderecos` (931k postcodes with coordinates); never a point per consumer unit (it is a private person’s address) |
| Distributed generation → substation | `NomSubEstacao` + `NumCoordN/ESub` | only 2,938 with coordinates | [ ] match `NomSubEstacao` by name to the EPE/ONS substations; it is the link from distributed generation to the grid |
| Substations (ONS) | `val_latitude/longitude` | 1,682 / 1,691 (99.5%) | [ ] (v1 uses only ONS) match with `br_epe_webmap.subestacoes_existente` (has lat/lon, voltage, concessionaire) by name + distance |
| Transformers | `nom_subestacao` → ONS substation | 1,832 / 1,834 (99.9%) | [x] matched by name **and** state in v1. It was: check names repeated across states (match by name **and** `id_estado`) |
| Reactive control | `nom_subestacao` → substation | 1,521 / 1,521 (100%) | — |
| Transmission lines (ONS, with attributes) | no geometry; from/to substation → point | 1,854 / 1,875 with both endpoints (98.9%) | [x] v1: 1,805 routes matched (name, then endpoints ≤ 10 km); 70 ONS lines without a route stay off the map. It was: bring the real EPE route (`linhas_transmissao_existente`, geometry + voltage + concessionaire) and match it to ONS by name/voltage; a straight segment between substations only as a last resort |
| Planned lines, offshore, H2, irradiation | their own geometry (EPE) | 100% | — |
| SIN reservoirs | `val_latitude/longitude` | 162 / 162 | [ ] bridge with the 168 in rios-do-brasil |
| Access requests (generator, distributor, consumer) | `nom_pontoconexao` → substation | not measured | [ ] measure the name match |
| Load interruptions | only `id_estado` | state | [ ] look for the substation/agent in the disturbance text; otherwise keep it per state |
| DEC/FEC (15,050 sets) | `IdeConjUndConsumidoras` | **no polygon in the mirror** | [ ] **scrape ANEEL’s consumer-set shapefile** (through the gate, source registered) |
| Distributors (tariff, DEC/FEC, distributed generation) | `SigAgente` / CNPJ | **no concession area in the mirror** | [ ] **scrape the distributors’ concession/permission areas** (ANEEL/SIGEL); alternative: municipality → dominant distributor by distributed generation |
| Luz para Todos | `id_municipio` | 5,438 municipalities | municipal boundaries from `br_geobr_mapas` |
| Consumption (MME) | state | state | [ ] consumption per municipality if a source appears |

Approach: one layer per entity with a `precisao` column (`exata`, `cep5`, `municipio`,
`subestacao`, `reta`), so the card can say where the point came from, as rios does with the ruler
explaining where the trend colour comes from.

## What the platform still lacks

- [ ] **Distribution grid** (street transformers, feeders, poles): it is in ANEEL’s **BDGD**, which
  is not in the mirror. Measured on 2026-11-27: 330 GB from 2016 to 2025, ~63 GB taking only the
  latest base of each distributor; it also has the consumer-set polygons (`CONJ`). Details and the
  pending decision in `etl-datasets.md`.
- [ ] SIGEL lines and substations with attributes (voltage, owner): broken at the source, see
  `infra_energia_pendencias.md`. Until then, geometry from EPE and attributes from ONS.
- [ ] CCEE (settlement price, contracts, consumption by class) — we did not have it, and on
  2026-11-27 the source blocked the Mac, the beelink and 272 Brazilian proxies (see
  `etl-datasets.md`; it later opened with a browser TLS fingerprint).
- [ ] Consumption per municipality (today only per state, from MME).

## Steps

1. [x] Decide the v1 scope — the suggestion was followed, plus planned projects (suggestion: map
   of plants + lines + substations, plant card with the hourly series, and the distributed
   generation mode per municipality).
2. [~] Key between bases — SIGA × ONS (series) done; SIGEL and EPE plants not yet: CEG (ANEEL SIGA
   × SIGEL × EPE × ONS), normalised to letters and digits, first 14 (gotcha `ceg_chave_com_siga` in
   `br_epe_webmap.yml`). Measure the match.
3. [~] Transformer → substation done (name + state); ONS × EPE substations not yet. Match ONS × EPE
   substations by name + coordinates; transformer → substation by `nom_subestacao`.
4. [x] Read the gotchas of `br_ons_*`, `br_aneel_*`, `br_epe_webmap`, `br_mme_*` before each join.
5. [x] Pipeline in the rios format (`baixa_*.py` → JSON gz → `monta_pagina.py`), a new repo in
   `../electra`, with no source endpoint in anything public.
6. [x] Measure the embedded size — 1.4 MB (monthly series, not hourly). Measure the embedded size
   (rios has 19 MB); hourly series go aggregated or on demand.
7. [ ] Bridges with rios-do-brasil: the reservoirs and dams of the large hydro plants are already
   there.
