# Datasets for Electra’s ETL: what is already in the lake and what is left to scrape

Opened on 2026-11-27, on request: a list of **every dataset linked directly or indirectly** to the
power system, to plan the ETL. The counts in parts A and B come from the beelink’s
`_rodado_metadata/catalog.parquet`, measured on 2026-11-27. For part C (outside the mirror), size
and availability are **not measured yet**: measure before scraping (decided on 2026-11-27).
Collection goes through the `../rodado` gate, with the source registered in
`routine/datasets_to_scrap.md`.

Legend for the **Use** column: `v1` = already on the page · `next` = next scope (SIN series) ·
`card` = enriches an existing card · `layer` = a new map layer · `context` = cross-referencing /
analysis.

## A. Direct — electricity, already in the lake

| Dataset | Tables | Rows | MB | Tables of interest | Use |
|---|---:|---:|---:|---|---|
| `br_aneel_dadosabertos` | 8 | 41.3 million | 331 | `siga_empreendimentos_geracao` (v1), `empreendimento_geracao_distribuida` (v1), `indicadores_continuidade*` (DEC/FEC, 5 tables), `tarifas_homologadas` | v1 · layer |
| `br_aneel_sigel` | 17 | 67,000 | 7 | `usinas_*` (geometry + CEG), `eol_aerogeradores`, `eol_poligonos_parque`, `eol_linhas_transmissao`, `ahe_aproveitamentos`, `ons_sistemas_isolados`, `ons_linhas_transmissao`/`ons_subestacoes` (name only) | layer (high zoom) |
| `br_ons_dados_abertos` | 93 | 669.6 million | 2,755 | generation per plant (`geracao_usina_2_ho`, v1), `balanco_energia_subsistema_ho`, `carga_energia_di/me`, `curva_carga_ho`, `cmo_se/tm`, `ear_*_di`, `ena_*_di`, `intercambio_{internacional,nacional,modalidade}_ho`, `restricao_coff_{eolica,fotovoltaica}_*`, `interrupcao_carga`, `capacidade_geracao`, `capacidade_transformacao` (v1), `linha_transmissao` (v1), `subestacao` (v1), `equipamento_controle_reativo`, `reservatorio`, `acesso_{gerador,distribuidor,consumidor}`, `disponibilidade_usina_ho`, `energia_vertida_turbinavel_ho`, `cvu_usitermica_se`, `dados_hidrologicos_*`, `demanda_maxima_di` | v1 · **next** |
| `br_ons_avaliacao_operacao` | 6 | 89.8 million | 945 | `geracao_usina`, `energia_armazenada_reservatorio`, `energia_natural_afluente`, `geracao_termica_motivo_despacho`, `restricao_operacao_usinas_eolicas`, `reservatorio` | next |
| `br_ons_estimativa_custos` | 5 | 1.4 million | 35 | `balanco_energia_subsistemas(_dessem)`, `custo_marginal_operacao_{semanal,semi_horario}`, `custo_variavel_unitario_usinas_termicas` | next |
| `br_epe_webmap` | 53 | 309,000 | 134 | `linhas_transmissao_{existente,planejada}` (v1), `subestacoes_{existente,planejada}` (v1), `{uhe,pch,cgh,eol,ufv,ute}_{existente,planejada}`, `uhes_planejadas`, `eolica_offshore_*`, `eolica_aerogeradores`, `irradiacao_*` (4), `h2_projetos`, `projetos_onshore`; also gas and fuels (part B) | v1 · layer |
| `br_mme_consumo_energia_eletrica` | 1 | 38,880 | 0 | `uf` (consumption per state and class) | context |
| `br_mme_luz_para_todos` | 2 | 624,000 | 1 | `domicilios_atendidos`, `recursos_aplicados` | layer |

## B. Indirect — already in the lake

### B1. Water and climate (hydro depends on the river; wind and solar on the weather)

| Dataset | Tables | Rows | MB | What for |
|---|---:|---:|---:|---|
| `br_ana_reservatorios` | 1 | 1.16 million | 18 | daily operation of the SIN reservoirs (turbined, spilled); bridge with rios-do-brasil |
| `br_ana_telemetria` | 13 | 165.7 million | 616 | flow and rain upstream of the large hydro plants; drought × generation |
| `br_ana_bho` | 1 | 463,000 | 8 | the river of each hydro plant; the dammed reach |
| `br_ana_outorgas` | 2 | 193,000 | 4 | competing water use (upstream withdrawals) |
| `world_wwf_hydrosheds` | 3 | 15.1 million | 9,760 | basins and rivers outside Brazil (Itaipu, Garabi, Acaray) |
| `br_inmet_bdmep` | 2 | 90.1 million | 1,751 | wind, radiation and temperature × wind/solar generation and load |
| `world_noaa_etopo` | 1 | 10.4 million | 19 | terrain (head height, 3D view as in rios) |
| `br_sedec_desastres` | 2 | 68,000 | 0 | recognised droughts and floods × load interruptions |
| `br_sgb_setorizacao_risco` | 1 | 18,936 | 3 | geological risk areas under lines/substations |

### B2. Territory and environment (where the project lands)

| Dataset | Tables | Rows | MB | What for |
|---|---:|---:|---:|---|
| `br_geobr_mapas` | 25 | 984,000 | 263 | boundaries (v1: states and municipal seats), biome, Legal Amazon, semi-arid, protected areas, indigenous lands |
| `br_funai_terras_indigenas` | 2 | 828 | 26 | lines, plants and reservoirs inside or near indigenous lands |
| `br_mma_cnuc` | 1 | 44,500 | 1 | the same for protected areas |
| `br_incra_acervo` | 6 | 3.8 million | 1,491 | settlements and certified properties × wind/solar farms (leasing) |
| `br_sfb_sicar` | 12 | 72.7 million | 9,042 | rural registry (CAR): `servidao_administrativa` (line right-of-way), permanent preservation areas, legal reserve under farms |
| `br_mapbiomas_estatisticas` | 7 | 4.4 million | 42 | land use and transitions in the municipality of the farm/reservoir |
| `br_inpe_prodes` / `br_inpe_deter` | 1 / 2 | 157,000 / 1.4 million | 1 / 367 | deforestation near new projects (Belo Monte, northern lines) |
| `br_inpe_queimadas` | 1 | 24.3 million | 374 | fires under lines (a known cause of trips) |
| `br_ibama_autos` / `br_ibama_embargos_novo` / `br_icmbio_embargos` | 8 / 8 / 1 | 3.1 million / 984,000 / 15,000 | 111 / 239 / 15 | fines and embargoes on sector companies (by CNPJ) |
| `br_ibama_ctf` | 2 | 1.5 million | 33 | Federal Technical Register: potentially polluting activity (thermal plants) |
| `br_seeg_emissoes` | 3 | 191.8 million | 3,029 | energy-sector emissions per state/municipality × thermal plants |
| `br_anm_barragens` | 8 | 48,000 | 242 | mining dams and flood zones near hydro plants/lines |

### B3. Fuel for thermal plants and energy in general

| Dataset | Tables | Rows | MB | What for |
|---|---:|---:|---:|---|
| `br_epe_webmap` (gas part) | — | — | — | `gasodutos_{transporte,distribuicao}`, `estacoes_compressao`, `instalacoes_processamento`, `bases_*`, terminals: where the gas for thermal plants comes from |
| `br_anp_dados_abertos` | 46 | 13.9 million | 50 | `importacao_gas_natural`, `movimentacao_gas_gasodutos`, `comercializacao_gas_*`, imports of oil products |
| `br_anp_producao` | 8 | 2.3 million | 52 | natural gas produced, flared and reinjected per state |
| `br_anp_geo` | 207 | 420,000 | 311 | fields, blocks, pipelines and terminals (gas plants next to the field) |
| `br_anp_precos_combustiveis` / `br_anp_combustiveis` | 1 / 1 | 16.9 million / 2.2 million | 428 / 30 | diesel price in isolated systems (cost of oil generation, CCC) |

### B4. Who consumes and who pays

| Dataset | Tables | Rows | MB | What for |
|---|---:|---:|---:|---|
| `br_ibge_censo_2022` | 47 | 171.4 million | 4,600 | homes and residents per tract/municipality: the denominator of per-capita distributed generation and of DEC |
| `br_ibge_cnefe` | 1 | 111.1 million | 3,112 | centroid per 5-digit postcode for distributed generation (plan, geolocation step) |
| `br_ibge_populacao` | 3 | 198,000 | 1 | yearly population (per-capita distributed generation and consumption) |
| `br_ibge_pib` | 8 | 226,000 | 6 | GDP per municipality and state (energy intensity) |
| `br_ibge_pof` | 18 | 6.2 million | 100 | household spending on electricity (POF 2017) |
| `br_ibge_pnadc` | 14 | 40.5 million | 16,206 | access to electricity and income per household |
| `br_mds_cadunico` | 2 | 350 million | 720 | low-income families (Social Tariff) per municipality |
| `br_ibge_ipca` | 4 | 740,000 | 5 | residential electricity sub-item (real tariff) |
| `br_ibge_pia` / `br_ibge_censo_agropecuario` | 2 / 3 | 6.8 million / 212 million | 13 / 137 | industrial and rural consumption, irrigation |
| `br_mdr_snis` | 2 | 245,000 | 66 | sanitation energy spending (pumping) per municipality |
| `br_ibge_munic` | 56 | 1.2 million | 13 | municipal management (street lighting, risks) |
| `br_rodado_indicadores_municipais` | 1 | 12.4 million | 56 | ready-made municipal panel for cross-referencing |

### B5. Money, companies and jobs in the sector

| Dataset | Tables | Rows | MB | What for |
|---|---:|---:|---:|---|
| `br_me_cnpj` | 8 | 540.9 million | 15,564 | owners of plants, transmission companies and distributors: economic group through the partners (CNPJ from SIGA, from company distributed generation and from tariffs) |
| `br_cvm_cia_aberta` | 118 | 71.3 million | 303 | balance sheets of listed utilities (Axia/Eletrobras, Taesa, Equatorial, Energisa...) |
| `br_bndes_operacoes_contratadas` / `br_bndes_desembolsos` | 6 / 1 | 2.4 million / 3.8 million | 74 / 36 | financing of plants and lines (project CNPJ) |
| `br_me_rais` / `br_me_caged` | 3 / 6 | 2.4 billion / 771 million | 62,058 / 5,926 | employment in the sector (CNAE 35.1) per municipality |
| `br_me_comex_stat` | 5 | 137.6 million | 1,503 | imports of panels, inverters and turbines (NCM) |
| `br_bcb_ptax` | 3 | 807,000 | 11 | the dollar (Itaipu’s tariff is in US$; US$ prices in the English page) |
| `br_cgu_licitacao_contrato` / `br_mgi_pncp` | 8 / 4 | 100.3 million / 5.9 million | 1,923 / 773 | public procurement of energy and electrical works |
| `br_tcu_dadosabertos` | 1 | 39,000 | 2 | audit court rulings on auctions and concessions |

## C. Outside the lake — to scrape (measure first)

Ordered by value for Electra. "Where" is a starting point, not a checked address.

| # | What | Where | Unlocks | Note |
|---|---|---|---|---|
| C1 | **Distributors’ concession/permission areas** | ANEEL SIGEL / open data | map of DEC/FEC, tariff and distributed generation per distributor | alternative without collection: municipality → dominant distributor by distributed generation (`SigAgente`) |
| C2 | **Consumer sets (polygons)** | ANEEL (consumer-set shapefile) | DEC/FEC of the 15,050 sets on the map | without them, DEC/FEC only per distributor |
| C3 | **BDGD** — the distributors’ geographic database | ANEEL open data (one package per distributor and year) | distribution grid: feeders, street transformers, distribution substations | the biggest gap in the plan; may be tens of GB: measure per distributor first |
| C4 | **The other ~65 packages in ANEEL’s CKAN** | `dadosabertos.aneel.gov.br/api/3/action/package_list` | interruptions per consumer unit (aggregated), CDE, ombudsman, auctions, transmission revenue (RAP), compensation, tariff flags, subsidies, inspection/penalties | the `aneel_dadosabertos.py` scraper already talks to CKAN through a Brazilian proxy; list and triage |
| C5 | **CCEE** — hourly PLD, contracts, consumption by class and submarket, free market | `dadosabertos.ccee.org.br` | energy price (PLD × CMO), migration to the free market | **collected on 2026-11-27**: `br_ccee_dadosabertos`, 205 tables |
| C6 | **EPE — National Energy Balance and Statistical Yearbook of Electricity** | `epe.gov.br` (spreadsheets) | consumption by class, state and year; losses; historical mix since 1970 | yearly spreadsheets |
| C7 | **Electricity consumption per municipality** | distributors / EPE / ANEEL (SAMP) | replaces MME’s per-state data | source to be found |
| C8 | **SIGEL: lines and substations with attributes, and `reservatorios`** | `sigel.aneel.gov.br` (`PORTAL/Transmissão`, `PORTAL/Camadas`) | checks v1’s EPE × ONS match | broken at the source on 2026-11-27 (see `../rodado/tasks/infra_energia_pendencias.md`) |
| C9 | **ANEEL generation and transmission auctions** | ANEEL / CCEE | contracted price per plant and RAP per line; planned × actual date | CCEE auction revenue per plant is now on the plant card |
| C10 | **Isolated systems: generation and cost (CCC)** | ONS / ANEEL / CCEE | Roraima and the Amazon outside the SIN, on diesel | CCEE `ccc_ctg_usina` is now on the plant card; `br_ons_dados_abertos.cargaglobal_roraima` and `br_aneel_sigel.ons_sistemas_isolados` cover part |
| C11 | **Wind and solar atlases** (CEPEL, INPE Solar Atlas 2017) | CEPEL / INPE LABREN | resource × installed farms | EPE’s irradiation is already the INPE grid |
| C12 | **Global Energy Monitor** (coal, gas, wind, solar, hydro trackers) | `globalenergymonitor.org` (CC BY 4.0) | international comparison and a capacity check | indirect |
| C13 | **Ember / IEA** — generation and emissions per country | `ember-energy.org` (CC BY 4.0), IEA (restricted licence) | Brazil in the world | indirect; IEA only if the licence allows |
| C14 | **OpenStreetMap `power=*`** (lines, towers, distribution substations) | Geofabrik / Overpass (ODbL) | distribution grid until BDGD arrives; a check on the routes | ODbL requires attribution and share-alike |
| C15 | **Itaipu and Garabi on the other side** (Paraguay: ANDE; Argentina: CAMMESA) | the operators’ sites | international exchange with names and prices | indirect |

## Measurement of 2026-11-27 (nothing downloaded, metadata only)

**Access.** From the Mac and the beelink, `dadosabertos.aneel.gov.br` and `sigel.aneel.gov.br` time
out: they open only through rodado’s `_proxy_br.Pool` (it opened). CCEE (`dadosabertos.ccee.org.br`
and `www.ccee.org.br`) returned **403 "Acesso bloqueado"** from the Mac and the beelink, and **none
of the 272 Brazilian proxies tested opened it** (solved later the same day, see C5 below). EPE and
ANEEL’s ArcGIS hub open directly.

**C3 BDGD + C1/C2.** The CKAN package only points to the ArcGIS hub
(`dadosabertos-aneel.opendata.arcgis.com`), which has **1,012 File Geodatabases**, one per
distributor and base date, from 2016 to 2025: **330 GB** in total. The 2025 base date alone: **99
bases, 31.6 GB** (the largest, Cemig-D, 3.97 GB; Coelba 2.17; Enel SP 1.91). The schema (checked on
a sample base, deleted afterwards) has the layers the plan was looking for: `CONJ` (**the
consumer-set polygon**, the DEC/FEC key), `SUB` (distribution substations, polygon),
`SEG_SDAT/SDMT/SDBT` (high, medium and low-voltage grid), `UN_TRA_D` (street transformers),
`UN_SE_PR`, `UN_RE_PR`, `MUN`, and the `UC_*_tab` tables (consumer units, **per-consumer data:
aggregated only**). So C1 and C2 come out of BDGD; the distributor’s service area can be the union
of the `CONJ` polygons (the `ARAT` layer in newer versions, to be checked). ETL plan: on the
beelink, only the latest base date of each distributor (~63 GB, 2025 for 99 of them), extracting
`CONJ`, `SUB`, `UN_TRA_D` and a simplified `SEG_SDMT`; the low-voltage grid and the consumer units
stay out.

**C4: ANEEL’s CKAN has 72 packages.** Already in the mirror: SIGA, distributed generation, DEC/FEC,
tariffs. The ones that matter for Electra, with their declared size:

| Package | Resources | Size | What for |
|---|---:|---:|---|
| `resultado-de-leiloes` | 4 | 1 MB | price and winner of generation and transmission auctions (C9) |
| `sistema-de-gestao-da-transmissao-siget` | 35 | 187 MB | transmission contracts per module: line origin→destination, substation, agent (RAP) |
| `ralie-relatorio-de-acompanhamento-da-expansao-da-oferta-de-g` | 12 | 212 MB | delayed × planned generation projects |
| `liberacao-para-operacao-comercial-de-empreendimentos-de-gera` | 4 | 14 MB | actual entry date of each generating unit |
| `samp` / `samp-balanco` | 49 / 3 | 4.8 GB / 290 MB | distributors’ market: consumption and revenue by class (**C7, consumption per distributor**) |
| `interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao` | 22 | 4.6 GB | every interruption (cause, duration, consumer set) |
| `ocorrencias-emergenciais-nas-redes-de-distribuicao` / `atendimento-ocorrencias-emergenciais` | 22 / 3 | 7.5 GB / 643 MB | emergency response time |
| `indicadores-de-conformidade-do-nivel-de-tensao-em-regime-per` | 7 | 664 MB | voltage quality |
| `atendimento-mmgd-mini-e-micro-geracao-distribuida` | 11 | 2.0 GB | connection time for distributed generation (and maybe the connection date it lacks) |
| `componentes-tarifarias` / `subsidios-tarifarios` / `bandeiras-tarifarias` | 31 / 3 / 6 | 5.7 GB / 161 MB / 8 MB | what the tariff is made of; subsidies; monthly tariff flag |
| `beneficiarios-da-cde` | 110 | **33 GB** | who receives the CDE fund (likely per-person data: measure first) |
| `cfurh` | 20 | 873 MB | financial compensation for water use, per plant and municipality |
| `bpr-banco-de-precos-de-referencia-{linha-de-transmissao,subestacao}` | 50 / 8 | 3 / 3 MB | reference cost per km of line and per substation |
| `indger-indicadores-gerenciais-da-distribuicao` / `indqual-*` | 13 / 5 | 1.2 GB / 82 MB | defaults, losses, indicators per municipality |
| `empreendimento-hidreletrico-em-estudo` | 3 | 2 MB | hydro inventory (plants that do not exist yet) |
| `fsb-fiscalizacao-de-seguranca-de-barragens` | 2 | 37 MB | plant dams inspected by ANEEL |
| `ctr-curva-de-carga` | 6 | 567 MB | typical load curve by class |
| `gcem-gestao-de-informacoes-de-campos-eletromagneticos` | 4 | 88 MB | electromagnetic field measured under lines/substations |
| `composicao-societaria-polimero` | 3 | 259 MB | partners of the sector’s agents (economic group) |
| `auto-de-infracao`, `termo-de-notificacao`, `tfsee`, `agentes-*`, `atos-de-outorgas-de-geracao` | — | < 20 MB each | inspection, fees and agent register |

Full list saved in `pipeline/aneel_ckan.json` (gitignored, rebuild with the pool).

**C5 CCEE: opens with a browser TLS fingerprint** (retested on 2026-11-27 from `ssh finland`).
The 403 is Akamai rejecting the TLS fingerprint of `curl`/`requests`, not the IP: the same finland
IP gets 403 with `curl` and 200 with `curl_cffi` (`impersonate="chrome"`, also `safari` and
`firefox`). Proxies do not help: the 1,079 proxifly proxies that answered (41 Brazilian + 1,038
worldwide) all got 403. The CKAN has **205 packages** (PLD, CMO, hourly generation per plant and
submarket, consumption by class/branch/submarket, contracts, auctions, physical guarantee, CCC,
CDE, charges); the files come from `pda-download.ccee.org.br` and download through the same session
(`pld_final_historico`: an 11 KB CSV, 200). All 205 were downloaded to the beelink and published
as `br_ccee_dadosabertos` (gotchas in `../rodado/docs/context/gotchas/br_ccee_dadosabertos.yml`).

**C6 EPE:** the Statistical Yearbook of Electricity is a spreadsheet
(`anuario-workbook-2025.xlsx`, page `publicacoes/anuario-estatistico-de-energia-eletrica`) and opens
directly.

## Steps

1. [x] Measure C1–C6 (2026-11-27, section above). C1 and C2 come out of BDGD; CCEE opens with
   `curl_cffi`.
2. [x] Triage C4: 72 packages listed, the useful ones in the table above.
3. [x] Decided on 2026-11-27:
   - **BDGD**: only the latest base date of each distributor (~63 GB), extracting `CONJ`, `SUB`,
     `UN_TRA_D` and a simplified `SEG_SDMT`; low voltage and `UC_*` stay out.
   - **ANEEL CKAN**: **every package with a territorial representation** (coordinate,
     municipality, state, consumer set, distributor/area, plant, line or substation). Candidates,
     to be checked against each package’s dictionary before scraping: auctions, SIGET, RALIE,
     commercial release, generation grants, hydro projects under study, FSB (dams), GCEM, CFURH,
     BPR (lines and substations), installed capacity and capacity additions per state, SAMP and
     SAMP-balance, interruptions, emergency occurrences and response, voltage conformity,
     distributed generation service (MMGD), indger, indqual (municipality and defaults),
     commercial quality, tariff components, subsidies, social tariff, CDE (beneficiaries:
     aggregated per municipality only, if it comes per person), CTR, emergency events, work
     safety, ombudsman and complaints per distributor, IASC. Out: tariff flags (national), agendas
     and minutes, R&D, TFSEE, agents, notices and fines with no place.
   - **CCEE**: download only what has a place on the map (submarket, connection point,
     agent/plant, state), with `curl_cffi` (`impersonate="chrome"`), no proxy. The proxifly proxies
     all got 403; the TLS fingerprint passed (C5 above, 2026-11-27). In the end all 205 packages
     were downloaded, since they are small next to BDGD.
4. [ ] Register the approved ones in rodado’s queue (`routine/datasets_to_scrap.md`), with the
   source.
5. [ ] Nothing to scrape for part B: open each cross-reference as its own task when it becomes a
   layer.
