# Tour: de onde vem cada número

Conferido em 2026-11-27. Roteiro reordenado no mesmo dia para a narrativa de flexibilidade (oferta variável → corte → risco de preço → geração atrás do medidor → C&I): as cenas `belo-monte`, `itaipu`, `sol` e `isolados` saíram do roteiro (as linhas abaixo ficam como registro). Frases de enquadramento sem número ("Oferta variável pede flexibilidade", "a diferença é um problema de flexibilidade") são leitura, não dado. Primeira via: os JSON do pipeline (`pipeline/*.json`, os mesmos que a
página embute). Segunda via: SQL direto no lake (`-readonly`), por outra consulta. Só as câmeras
se ajustam olhando capturas; número ou frase novos precisam passar pelas duas vias e entrar aqui.

| Cena | Afirmação | 1ª via (pipeline) | 2ª via (lake) |
|---|---|---|---|
| abertura | 220,9 GW, 6.792 usinas; quase metade da água | `usinas.json`: 220,90 GW; 6.792 sem os sistemas individuais; UHE 103,24 GW = 46,7% | SIGA em operação: 220,93 GW, UHE 103,24 GW |
| belo-monte | Belo Monte 11,2 GW desde 2016; Tucuruí 8,5 GW a 250 km a leste | `usinas.json`: 11.233,1 MW, entrada 2016; Tucuruí 8.535 MW; distância entre as coordenadas ≈ 249 km | SIGA: `max_by(NomEmpreendimento, MdaPotenciaFiscalizadaKw)` = Belo Monte, 11.233.100 kW |
| linha-cc | 2.518 km, 800 kV CC, desde 2019 | `rede.json`: "LT 800 kV CC Xingu - Terminal Rio" C1 e C2, 2.518 km (ONS), ano 2019 | ONS `linha_transmissao`: XINGU / TERMINAL RIO, 2.518 km, 800 kV, entrada 2019-08-22 |
| itaipu | ANEEL 7 GW (parte brasileira); ONS 14 GW | `usinas.json`: Itaipu (Parte Brasileira) 7.000 MW; série do ONS chega a 11.373 MWmed | gotcha `capacidade_geracao_ceg_com_zero`: Itaipu 14.000 MW no ONS e 7.000 na ANEEL |
| vento | 34,9 GW; 93% no Nordeste; BA + RN = 22,6 GW | `usinas.json`: 34,94 GW; NE 93,3%; BA 11,83 + RN 10,73 | SIGA EOL em operação: 34,94 GW, NE 93,3% |
| corte | 12 meses: 26% eólica, 41% solar | `sin.json`: 25,6% e 40,9% (dez/2025–nov/2026) | ONS `restricao_coff_*_tm`, mesma janela, limitada ÷ (gerada + limitada): 25,6% e 40,9% |
| sol | 23,8 GW; MG 8,8 GW | `usinas.json`: UFV 23,82–23,84 GW; MG 8,78 | SIGA UFV por UF: MG 8,78, BA 3,22 |
| matriz | 2005: 92% água; 2025: 58%, vento + sol 30% | `sin.json` (média dos meses): 2005 hid 92,5%; 2025 hid 57,7%, eol 16,4 + sol 13,1 | ONS balanço SIN, soma das horas: 2005 92,4%; 2025 57,7%, eólica + solar 29,6% |
| seca-2021 | reservatórios a 24%; CMO R$ 2.734/MWh em ago/2021, o maior da série | `sin.json`: EAR SIN no fim de set/2021 24,2%; CMO máximo de todos os subsistemas 2.733,9 em 2021-08 | ONS `ear_subsistema_di`: mínimo diário de 2021 23,6%; `cmo_se` SE ago/2021 2.734. O EAR mais baixo da série é out/2017 (17,8%): por isso a frase não diz "pior seca" |
| telhados | 4,69 mi sistemas, 54,4 GW, o dobro de Belo Monte + Tucuruí + Itaipu (26,8 GW) | `gd.json`: 4.691.675 (7 municípios sem sede ficam fora, 791 instalações), 54,37 GW | GD direto: 4.692.466 linhas, 54,38 GW. Belo Monte 11,23 + Tucuruí 8,54 + Itaipu (parte brasileira) 7,0 = 26,8 GW |
| c-i | comércio + indústria: 18,2 GW em 480 mil sistemas | `gd.json` (`ci`, `kwci`, de 2026-11-27): 479.508 sistemas, 18,18 GW nas sedes | GD por `DscClasseConsumo`: Comercial 422.369 / 14,44 GW + Industrial 57.207 / 3,74 GW = 479.576 / 18,18 GW. MG lidera (2,97 GW) |
| isolados | Portel: 5.708 casas com painel próprio, cadastradas como usina | `usinas.json`: agregado de Portel `q` = 5.708 | SIGA: ≤ 10 kW, regime "(REG)", município Portel - PA: 5.708 |
| planejado | 433 linhas, 33.782 km | `rede.json`: 433 traçados planejados, 33.781 km somando `km` | EPE `linhas_transmissao_planejada`: 433, 33.782 km pela geometria (a coluna `extensao` mistura metros e km) |
