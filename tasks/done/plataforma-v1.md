# Plataforma da energia elétrica do Brasil — Electra (irmã do rios-do-brasil)

Aberto em 2026-11-27, a pedido. **Fechado em 2026-11-27 com a v1 no ar** (https://rafapolo.github.io/electra/);
os itens ainda abertos abaixo passaram para `../proximas-camadas.md` e `../etl-datasets.md`.
**v1 construída no mesmo dia** (`index.html`, 1,5 MB, já com as séries do SIN; ver
"v1 — feito em 2026-11-27" abaixo); o resto do plano segue aberto. As contagens abaixo
foram medidas no beelink em 2026-11-27 (`_rodado_metadata` + `count(*)`, `-readonly`).

## A ideia

Uma página autocontida no molde do `../rios-do-brasil` (HTML único, dados embutidos em
gzip+base64, MapLibre vendorizada, abre por `file://`, pipeline Python que lê do beelink),
mas sobre o sistema elétrico: **de onde vem a energia, por onde ela passa e onde ela chega**.

- **Mapa**: usinas (por fonte e potência), geração distribuída por município, linhas de
  transmissão (por tensão) e subestações/transformadores da rede básica, mais as obras planejadas.
- **Ficha** de cada usina, linha, subestação e município (o painel lateral do rios).
- **Séries**: geração horária por usina desde 2000, carga, reservatórios (EAR/ENA), custo
  marginal, corte de eólica e solar (*curtailment*), intercâmbio com outros países.
- **Distribuição**: DEC/FEC por conjunto e distribuidora, tarifas, Luz para Todos.
- **Tour** com fatos conferidos por duas vias, como o `design/tour.md` do rios.

## v1 — feito em 2026-11-27

Recorte: a sugestão do passo 1 (mapa de usinas + LT + SE, ficha da usina com a série do ONS,
GD por município), mais as obras planejadas da EPE. Pipeline em `pipeline/`, medido assim:

| Script | Saída | Medido |
|---|---|---|
| `baixa_usinas.py` | `usinas.json` | 22.826 CodCEG em operação (22.829 linhas, 3 CEG duplicados), 220,90 GW; 396 na sede do município (`ap=1`), 1 sem lugar |
| · sistemas individuais | idem, `ap=2` | **16.033 registros ≤ 10 kW de distribuidora em regime "(REG)"** — painéis em casas isoladas (13,1 mil Equatorial PA, 2,9 mil Energisa MS), 16,8 MW. O SIGA traz nome do morador e coordenada da casa: viram 61 registros por município e fonte, sem nome (16.003 UFV, 14 UTE, 10 CGH, 6 EOL). Usina ≤ 100 kW cujo dono não tem marca de pessoa jurídica sai sem o proprietário (48). Das "22,8 mil usinas", só **6.792** são usinas |
| `baixa_rede.py` | `rede.json` | 1.875 LT ativas do ONS, 196.932 km; traçado EPE casado ao ONS em 1.805 / 2.243 (975 pelo nome, 830 pelas pontas a ≤ 10 km da SE de/para); **96,3% das LT do ONS ganham traçado**; 433 planejadas, 33.782 km pela geometria |
| · subestações | idem | 907 `id_subestacao` com coordenada (900 nomes); 1.832 / 1.834 transformadores casados por nome+UF, 471 GVA; 179 SE planejadas |
| `baixa_geracao.py` | `geracao.json` | 638 CEG na série horária (o resto é "conjunto", `ceg='-'`, 24 mi de linhas); 531 com série, 440 casam com usina em operação do SIGA |
| `baixa_gd.py` | `gd.json` | 4.692.466 instalações, 54,38 GW, 5.568 municípios (7 sem sede no geobr, 791 instalações) |

| `baixa_sin.py` | `sin.json` | 323 meses (2000-01 → 2026-11) × N, NE, S, SE, SIN: carga e geração por fonte, EAR (último dia do mês), CMO (média das semanas), corte de eólica e solar, intercâmbio com Argentina, Uruguai e Paraguai. Conferência 2025: eólica 111,07 TWh e 43,93 cortados, solar 31,72 e 19,12 (batem com a gotcha), carga média 79.668 MWmed |

Painel "Operação do sistema" (botão no painel lateral, ou `?sistema=1`): cinco gráficos
mensais por subsistema e janela (desde 2000, 10 anos, 3 anos). Nos últimos 12 meses o
corte foi de 26% da eólica e 41% da solar no SIN, quase todo no Nordeste.

Na página: fator de capacidade dos últimos 12 meses na ficha; onde a série passa 10% da
potência ANEEL (Itaipu: ONS mede 14 GW, ANEEL 7 GW) a ficha avisa e não calcula o fator.
GD não tem data de conexão (`DthAtualizaCadastralEmpreend` é atualização de cadastro), então
não há crescimento no tempo.

## Quanto temos (2026-11-27)

### Entidades

| O quê | Quantos | Grandeza | Tabela |
|---|---:|---|---|
| Usinas em operação (cadastro ANEEL) | 22.829 | 220,8 GW fiscalizados | `br_aneel_dadosabertos.siga_empreendimentos_geracao` |
| · hidrelétricas grandes (UHE) | 216 | 103,2 GW | idem, `SigTipoGeracao` |
| · térmicas (UTE) | 2.996 | 49,9 GW | idem |
| · eólicas (EOL) | 1.138 | 34,9 GW | idem |
| · solares centralizadas (UFV) | 17.328 | 23,8 GW | idem |
| · PCH | 433 | 6,1 GW | idem |
| · nucleares (UTN) | 2 | 2,0 GW | idem |
| · CGH | 716 | 0,9 GW | idem |
| Usinas em construção / não iniciadas | 142 / 2.075 | — | idem, `DscFaseUsina` |
| Geração distribuída (telhado etc.) | 4,69 mi | 54,4 GW, 5.568 municípios, 103 distribuidoras | `br_aneel_dadosabertos.empreendimento_geracao_distribuida` |
| Aerogeradores com coordenada | 16.993 | — | `br_aneel_sigel.eol_aerogeradores` |
| Usinas com operação do ONS (CEG ativos) | 1.995 | — | `br_ons_dados_abertos.capacidade_geracao` |
| Usinas com geração horária em 2025+ | 434 | série desde 2000-01-01 até 2026-11-21 | `br_ons_dados_abertos.geracao_usina_2_ho` |
| Linhas de transmissão ativas (rede básica) | 1.875 | 196.932 km | `br_ons_dados_abertos.linha_transmissao` |
| Linhas de transmissão com geometria | 2.243 existentes + 433 planejadas | planejada ~33,8 mil km pela geometria (ver gotcha) | `br_epe_webmap.linhas_transmissao_*` |
| Subestações | 909 distintas (ONS) · 927 existentes + 179 planejadas (EPE) | — | `br_ons_dados_abertos.subestacao`, `br_epe_webmap.subestacoes_*` |
| Transformadores ativos (rede básica) | 1.834 | 471.442 MVA | `br_ons_dados_abertos.capacidade_transformacao` |
| Equipamentos de controle reativo ativos | 1.521 | 145.820 Mvar | `br_ons_dados_abertos.equipamento_controle_reativo` |
| Reservatórios do SIN | 162 | — | `br_ons_dados_abertos.reservatorio` |
| Interrupções de carga registradas | 8.389 | — | `br_ons_dados_abertos.interrupcao_carga` |
| Conjuntos elétricos com DEC/FEC | 15.050 | 117 distribuidoras, 2000–2026 | `br_aneel_dadosabertos.indicadores_continuidade` |
| Distribuidoras com tarifa homologada | 116 | — | `br_aneel_dadosabertos.tarifas_homologadas` |
| Domicílios ligados pelo Luz para Todos | 3,88 mi | 5.438 municípios, 2004–2026 | `br_mme_luz_para_todos.domicilios_atendidos` |
| Pontos de irradiação solar (grade) | 72.207 × 4 tipos | — | `br_epe_webmap.irradiacao_*` |
| Eólica offshore: projetos / torres anemométricas | 68 / 657 | — | `br_epe_webmap` |
| Projetos de hidrogênio | 31 | — | `br_epe_webmap.h2_projetos` |

Conferências: os 220,8 GW batem com a gotcha `siga_potencia_outorgada_inclui_nao_construido`
(221 GW); 197 mil km de rede básica e ~55 GW de GD estão na ordem de grandeza conhecida do
setor. A série de geração por usina não cobre as 22,8 mil usinas: só as despachadas pelo ONS.

### Tabelas por dataset

| Dataset | Tabelas | Linhas | O que tem |
|---|---:|---:|---|
| `br_ons_dados_abertos` | 93 | ~670 mi | operação do SIN: geração, carga, reservatórios, CMO, intercâmbio, curtailment, cadastro da rede básica, indicadores de confiabilidade |
| `br_ons_avaliacao_operacao` | 6 | ~90 mi | geração por usina, EAR/ENA, despacho térmico, restrição de eólicas |
| `br_ons_estimativa_custos` | 5 | ~1,4 mi | balanço por subsistema, CMO semanal e semi-horário, CVU |
| `br_aneel_dadosabertos` | 8 | ~41 mi | SIGA, GD, DEC/FEC (+ compensações), tarifas |
| `br_aneel_sigel` | 17 | ~67 mil | usinas e aerogeradores com geometria, LT e SE do ONS (só nome) |
| `br_epe_webmap` | 53 | ~0,3 mi | existente × planejado, offshore, irradiação, H2; também gás e combustíveis |
| `br_mme_consumo_energia_eletrica` | 1 | 38.880 | consumo por UF |
| `br_mme_luz_para_todos` | 2 | ~0,6 mi | domicílios atendidos e recursos |

Lista completa com linhas e MB: `~/rodado/_rodado_metadata` filtrando esses datasets.

## Geolocalização de tudo (medido em 2026-11-27)

Como a plataforma é mapa, toda entidade precisa de ponto, linha ou polígono. Já há dado para
quase tudo; o que falta é casar.

| Entidade | Como localizar | Cobertura medida | A fazer |
|---|---|---:|---|
| Usinas (SIGA, em operação) | `NumCoordN/EEmpreendimento` próprios | 22.430 / 22.829 (98,3%) | [x] feito na v1: 398 na sede, 1 sem município casado. Era: 399 sem coordenada válida (364 UFV, 18 UTE, 15 CGH, 2 EOL): o SIGEL só cobre 4 por CEG; cair para o centroide do município (`DscMuninicpios`), marcado como aproximado |
| Usinas (SIGEL / EPE) | geometria própria | 100% | [ ] usar o polígono do parque eólico (`eol_poligonos_parque`) e o aerogerador (16.993) no zoom alto |
| Usinas do ONS (série horária) | CEG → SIGA | 1.988 / 1.995 CEG (99,6%) | [ ] olhar os 7 que não casam; na série horária são 440 / 531 (os outros são usinas desativadas ou fora do SIGA em operação) |
| Geração distribuída (4,69 mi) | município IBGE (100%) ou **CEP de 5 dígitos** (a ANEEL mascara os 3 últimos: `65430***`) → centroide dos endereços do CNEFE com esse prefixo | município 100%; CEP-5 casa 4.455.891 / 4.692.466 (95,0%; 73,6 mil sem CEP) | [ ] tabela `cep5 → centroide` a partir de `br_ibge_cnefe.enderecos` (931 mil CEPs com coordenada); nunca ponto por UC (é endereço de pessoa física) |
| GD → subestação | `NomSubEstacao` + `NumCoordN/ESub` | só 2.938 com coordenada | [ ] casar `NomSubEstacao` por nome com as subestações EPE/ONS; é a ligação GD → rede |
| Subestações (ONS) | `val_latitude/longitude` | 1.682 / 1.691 (99,5%) | [ ] (v1 usa só o ONS) casar com `br_epe_webmap.subestacoes_existente` (tem lat/lon, tensão, concessionária) por nome + distância |
| Transformadores | `nom_subestacao` → subestação ONS | 1.832 / 1.834 (99,9%) | [x] casado por nome **e** UF na v1. Era: conferir nomes repetidos entre estados (casar por nome **e** `id_estado`) |
| Controle reativo | `nom_subestacao` → subestação | 1.521 / 1.521 (100%) | — |
| Linhas de transmissão (ONS, com atributos) | sem geometria; subestação de/para → ponto | 1.854 / 1.875 com as duas pontas (98,9%) | [x] v1: 1.805 traçados casados (nome, depois pontas ≤ 10 km); 70 LT do ONS sem traçado ficam fora do mapa. Era: trazer o traçado real da EPE (`linhas_transmissao_existente`, geometria + tensão + concessionária) e casar com o ONS por nome/tensão; segmento reto entre subestações só como último recurso |
| Linhas planejadas, offshore, H2, irradiação | geometria própria (EPE) | 100% | — |
| Reservatórios do SIN | `val_latitude/longitude` | 162 / 162 | [ ] ponte com os 168 do rios-do-brasil |
| Pedidos de acesso (gerador, distribuidor, consumidor) | `nom_pontoconexao` → subestação | não medido | [ ] medir casamento por nome |
| Interrupções de carga | só `id_estado` | UF | [ ] procurar a subestação/agente no texto da perturbação; senão fica por UF |
| DEC/FEC (15.050 conjuntos) | `IdeConjUndConsumidoras` | **sem polígono no espelho** | [ ] **raspar o shapefile dos conjuntos elétricos da ANEEL** (pelo gate, fonte registrada) |
| Distribuidoras (tarifa, DEC/FEC, GD) | `SigAgente` / CNPJ | **sem área de concessão no espelho** | [ ] **raspar a área de concessão/permissão das distribuidoras** (ANEEL/SIGEL); alternativa: município → distribuidora dominante pela GD |
| Luz para Todos | `id_municipio` | 5.438 municípios | malha municipal de `br_geobr_mapas` |
| Consumo (MME) | UF | UF | [ ] consumo por município se aparecer fonte |

Caminho: uma camada por entidade com uma coluna `precisao` (`exata`, `cep5`, `municipio`,
`subestacao`, `reta`), para a ficha dizer de onde veio o ponto, como o rios faz com a régua
de onde vem a cor da tendência.

## O que falta para a plataforma

- [ ] **Rede de distribuição** (transformadores de rua, alimentadores, postes): está na
  **BDGD da ANEEL**, que não está no espelho. Medida em 2026-11-27: 330 GB de 2016 a 2025,
  ~63 GB pegando só a base mais recente de cada distribuidora; traz também os polígonos dos
  conjuntos (`CONJ`). Detalhes e decisão pendente em `etl-datasets.md`.
- [ ] LT e SE do SIGEL com atributos (tensão, dono): fonte quebrada, ver
  `infra_energia_pendencias.md`. Até lá, geometria pela EPE e atributos pelo ONS.
- [ ] CCEE (preço de liquidação, contratos, consumo por classe) — não temos, e em 2026-11-27 a
  fonte bloqueou o Mac, o beelink e 272 proxies BR (ver `etl-datasets.md`).
- [ ] Consumo por município (hoje só UF no MME).

## Passos

1. [x] Decidir o recorte da v1 — seguida a sugestão, mais as obras planejadas (sugestão: mapa de usinas + LT + SE, ficha da usina com a
   série horária, e o modo GD por município).
2. [~] Chave entre bases — SIGA × ONS (série) feito; SIGEL e EPE usinas ainda não: CEG (ANEEL SIGA × SIGEL × EPE × ONS), normalizada para letras e
   dígitos, 14 primeiros (gotcha `ceg_chave_com_siga` em `br_epe_webmap.yml`). Medir casamento.
3. [~] transformador → subestação feito (nome+UF); SE ONS × EPE ainda não. Casar subestação ONS × EPE por nome+coordenada; transformador → subestação por
   `nom_subestacao`.
4. [x] Ler as gotchas de `br_ons_*`, `br_aneel_*`, `br_epe_webmap`, `br_mme_*` antes de cada join.
5. [x] Pipeline no formato do rios (`baixa_*.py` → JSON gz → `monta_pagina.py`), repo novo
   em `../electra`, sem endpoint de fonte no que for público.
6. [x] Medir tamanho embutido — 1,4 MB (série mensal, não horária). Medir tamanho embutido (o rios tem 19 MB); séries horárias vão agregadas ou sob demanda.
7. [ ] Pontes com o rios-do-brasil: reservatórios e barragens das UHE já estão lá.
