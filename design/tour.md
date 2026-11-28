# Tour: where each number comes from

Checked on 2026-11-27. The script was reordered the same day around the flexibility narrative
(variable supply → curtailment → price risk → behind-the-meter generation → C&I): the scenes
`belo-monte`, `itaipu`, `sol` and `isolados` left the script (their rows below stay as a record).
Framing sentences with no number ("Variable supply calls for flexibility", "the gap is a
flexibility problem") are interpretation, not data.

First source: the pipeline JSON (`pipeline/*.json`, the same files the page loads). Second source:
SQL run directly on the lake (`-readonly`), through a different query. Only the cameras are tuned
by looking at screenshots; any new number or sentence must pass both sources and be recorded here.

| Scene | Claim | 1st source (pipeline) | 2nd source (lake) |
|---|---|---|---|
| abertura | 220.9 GW, 6,792 plants; almost half from water | `usinas.json`: 220.90 GW; 6,792 without the individual systems; hydro (UHE) 103.24 GW = 46.7% | SIGA in operation: 220.93 GW, UHE 103.24 GW |
| belo-monte | Belo Monte 11.2 GW since 2016; Tucuruí 8.5 GW, 250 km to the east | `usinas.json`: 11,233.1 MW, entry 2016; Tucuruí 8,535 MW; distance between the coordinates ≈ 249 km | SIGA: `max_by(NomEmpreendimento, MdaPotenciaFiscalizadaKw)` = Belo Monte, 11,233,100 kW |
| linha-cc | 2,518 km, 800 kV DC, since 2019 | `rede.json`: "LT 800 kV CC Xingu - Terminal Rio" C1 and C2, 2,518 km (ONS), year 2019 | ONS `linha_transmissao`: XINGU / TERMINAL RIO, 2,518 km, 800 kV, entry 2019-08-22 |
| itaipu | ANEEL 7 GW (Brazilian share); ONS 14 GW | `usinas.json`: Itaipu (Parte Brasileira) 7,000 MW; the ONS series reaches 11,373 MWavg | gotcha `capacidade_geracao_ceg_com_zero`: Itaipu 14,000 MW at ONS and 7,000 at ANEEL |
| vento | 34.9 GW; 93% in the Northeast; BA + RN = 22.6 GW | `usinas.json`: 34.94 GW; NE 93.3%; BA 11.83 + RN 10.73 | SIGA wind (EOL) in operation: 34.94 GW, NE 93.3% |
| corte | 12 months: 26% of wind, 41% of solar | `sin.json`: 25.6% and 40.9% (Dec/2025–Nov/2026) | ONS `restricao_coff_*_tm`, same window, curtailed ÷ (generated + curtailed): 25.6% and 40.9% |
| sol | 23.8 GW; MG 8.8 GW | `usinas.json`: solar (UFV) 23.82–23.84 GW; MG 8.78 | SIGA UFV by state: MG 8.78, BA 3.22 |
| matriz | 2005: 92% water; 2025: 58%, wind + solar 30% | `sin.json` (mean of the months): 2005 hydro 92.5%; 2025 hydro 57.7%, wind 16.4 + solar 13.1 | ONS SIN balance, sum of the hours: 2005 92.4%; 2025 57.7%, wind + solar 29.6% |
| seca-2021 | reservoirs down to 24%; marginal cost (CMO) R$ 2,734/MWh in Aug/2021, the highest in the series | `sin.json`: SIN stored energy (EAR) at the end of Sep/2021 24.2%; highest CMO across subsystems 2,733.9 in 2021-08 | ONS `ear_subsistema_di`: 2021 daily minimum 23.6%; `cmo_se` SE Aug/2021 2,734. The lowest EAR in the series is Oct/2017 (17.8%), which is why the sentence does not say "worst drought" |
| seca-2021 (2026-11-28) | reservoirs down to 24%; PLD at the R$ 583.88/MWh ceiling in Jul and Aug/2021 (≈ US$ 112); power generation emitted 57.6 Mt CO₂e, 75% more than in 2020 | `sin.json`: PLD SE Jul and Aug/2021 583.9; mean PTAX Jul 5.1567 and Aug 5.2517 (113.2 and 111.2 US$/MWh); `emis.pub` 2020 32.99, 2021 57.61 (+74.6%) | CCEE `pld_media_mensal` SE 202107 and 202108 = 583.88 (Sep 577.37); SEEG `uf` (its own codes: gas 14 = GWP-AR5, category 11) 2020 32.99, 2021 57.61. The old sentence (CMO R$ 2,734 in Aug/2021) was dropped: the PLD is what consumers pay |
| preco-hora | hourly PLD since 2021; last 12 full months (Nov/2025–Oct/2026, the same window as the panel): average same-day swing of R$ 270/MWh in the Southeast (US$ 52) | `sin.json` `amp` SE (months with ≥ 28 days), mean of the 12: 270; converted month by month at PTAX: 52.2 | CCEE `pld_horario` DISTINCT, 365 days, daily maximum − minimum: 269.9; converted at the daily PTAX: 52.1; on 49.9% of days it exceeded R$ 200 |
| preco-hora (2026-11-28) | at 6 pm the Southeast PLD is triple the midday price, yet the free market uses only 8% less (window Oct/2025–Sep/2026, the last 12 months with hourly consumption published) | `sin.json` `perfil.SE`: PLD hour 18 361.7 ÷ hour 12 119.9 = 3.02; free-market load (free + special consumers) hour 12 15,430 MWavg, hour 18 14,192: −8.0% | CCEE `pld_horario` DISTINCT by hour, without the join to consumption: 361.7 / 119.9 = 3.018 (the peak hour is 18, the minimum 10); `consumo_horario_perfil_agente` summed by `PERIODO_COMERCIALIZACAO` ÷ days: 15,430 and 14,192, −8.0%. The R$ 270 / US$ 52 swing keeps its own window (Nov/2025–Oct/2026) |
| c-i (free market) | 41% of consumption on the free market | `sin.json` `acl`, mean of the 12 months: 41.3% | CCEE `consumo_mensal_ambiente_comercializacao`, sum of ACL ÷ (ACL + ACR), Oct/2025–Sep/2026: 41.3% |
| telhados | 4.69 million systems, 54.4 GW, twice Belo Monte + Tucuruí + Itaipu (26.8 GW) | `gd.json`: 4,691,675 (7 municipalities without a seat are left out, 791 installations), 54.37 GW | Distributed generation directly: 4,692,466 rows, 54.38 GW. Belo Monte 11.23 + Tucuruí 8.54 + Itaipu (Brazilian share) 7.0 = 26.8 GW |
| c-i | commerce + industry: 18.2 GW across 480,000 systems | `gd.json` (`ci`, `kwci`, from 2026-11-27): 479,508 systems, 18.18 GW at the seats | Distributed generation by `DscClasseConsumo`: Commercial 422,369 / 14.44 GW + Industrial 57,207 / 3.74 GW = 479,576 / 18.18 GW. MG leads (2.97 GW) |
| isolados | Portel: 5,708 homes with their own panel, registered as plants | `usinas.json`: Portel aggregate `q` = 5,708 | SIGA: ≤ 10 kW, regime "(REG)", municipality Portel - PA: 5,708 |
| planejado | 433 lines, 33,782 km | `rede.json`: 433 planned routes, 33,781 km summing `km` | EPE `linhas_transmissao_planejada`: 433, 33,782 km from the geometry (the `extensao` column mixes metres and km) |
