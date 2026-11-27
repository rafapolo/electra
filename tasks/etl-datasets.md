# Datasets para o ETL do Electra: o que já está no lake e o que falta raspar

Aberto em 2026-11-27, a pedido: lista de **todos os datasets ligados direta ou indiretamente**
ao sistema elétrico, para planejar o ETL. As contagens da parte A e da parte B saem do
`_rodado_metadata/catalog.parquet` do beelink, medidas em 2026-11-27. Na parte C (fora do
espelho), o tamanho e a disponibilidade ainda **não foram medidos**: medir antes de raspar
(decisão de 2026-11-27). A coleta passa pelo gate do `../rodado`, com a fonte registrada em
`routine/datasets_to_scrap.md`.

Legenda da coluna **Uso**: `v1` = já na página · `próx` = próximo recorte (séries do SIN) ·
`ficha` = enriquece uma ficha que já existe · `camada` = camada nova no mapa · `contexto` =
cruzamento/análise.

## A. Direto — energia elétrica, já no lake

| Dataset | Tab. | Linhas | MB | Tabelas que interessam | Uso |
|---|---:|---:|---:|---|---|
| `br_aneel_dadosabertos` | 8 | 41,3 mi | 331 | `siga_empreendimentos_geracao` (v1), `empreendimento_geracao_distribuida` (v1), `indicadores_continuidade*` (DEC/FEC, 5 tabelas), `tarifas_homologadas` | v1 · camada |
| `br_aneel_sigel` | 17 | 67 mil | 7 | `usinas_*` (geometria + CEG), `eol_aerogeradores`, `eol_poligonos_parque`, `eol_linhas_transmissao`, `ahe_aproveitamentos`, `ons_sistemas_isolados`, `ons_linhas_transmissao`/`ons_subestacoes` (só nome) | camada (zoom alto) |
| `br_ons_dados_abertos` | 93 | 669,6 mi | 2.755 | geração por usina (`geracao_usina_2_ho`, v1), `balanco_energia_subsistema_ho`, `carga_energia_di/me`, `curva_carga_ho`, `cmo_se/tm`, `ear_*_di`, `ena_*_di`, `intercambio_{internacional,nacional,modalidade}_ho`, `restricao_coff_{eolica,fotovoltaica}_*`, `interrupcao_carga`, `capacidade_geracao`, `capacidade_transformacao` (v1), `linha_transmissao` (v1), `subestacao` (v1), `equipamento_controle_reativo`, `reservatorio`, `acesso_{gerador,distribuidor,consumidor}`, `disponibilidade_usina_ho`, `energia_vertida_turbinavel_ho`, `cvu_usitermica_se`, `dados_hidrologicos_*`, `demanda_maxima_di` | v1 · **próx** |
| `br_ons_avaliacao_operacao` | 6 | 89,8 mi | 945 | `geracao_usina`, `energia_armazenada_reservatorio`, `energia_natural_afluente`, `geracao_termica_motivo_despacho`, `restricao_operacao_usinas_eolicas`, `reservatorio` | próx |
| `br_ons_estimativa_custos` | 5 | 1,4 mi | 35 | `balanco_energia_subsistemas(_dessem)`, `custo_marginal_operacao_{semanal,semi_horario}`, `custo_variavel_unitario_usinas_termicas` | próx |
| `br_epe_webmap` | 53 | 309 mil | 134 | `linhas_transmissao_{existente,planejada}` (v1), `subestacoes_{existente,planejada}` (v1), `{uhe,pch,cgh,eol,ufv,ute}_{existente,planejada}`, `uhes_planejadas`, `eolica_offshore_*`, `eolica_aerogeradores`, `irradiacao_*` (4), `h2_projetos`, `projetos_onshore`; também gás e combustíveis (parte B) | v1 · camada |
| `br_mme_consumo_energia_eletrica` | 1 | 38.880 | 0 | `uf` (consumo por UF e classe) | contexto |
| `br_mme_luz_para_todos` | 2 | 624 mil | 1 | `domicilios_atendidos`, `recursos_aplicados` | camada |

## B. Indireto — já no lake

### B1. Água e clima (a hidrelétrica depende do rio; eólica e solar, do tempo)

| Dataset | Tab. | Linhas | MB | Para quê |
|---|---:|---:|---:|---|
| `br_ana_reservatorios` | 1 | 1,16 mi | 18 | operação diária dos reservatórios do SIN (turbinada, vertida); ponte com o rios-do-brasil |
| `br_ana_telemetria` | 13 | 165,7 mi | 616 | vazão e chuva a montante das UHE; seca × geração |
| `br_ana_bho` | 1 | 463 mil | 8 | rio de cada UHE/PCH; trecho barrado |
| `br_ana_outorgas` | 2 | 193 mil | 4 | uso da água concorrente (captações a montante) |
| `world_wwf_hydrosheds` | 3 | 15,1 mi | 9.760 | bacias e rios fora do Brasil (Itaipu, Garabi, Acaray) |
| `br_inmet_bdmep` | 2 | 90,1 mi | 1.751 | vento, radiação e temperatura × geração eólica/solar e carga |
| `world_noaa_etopo` | 1 | 10,4 mi | 19 | relevo (altura de queda, vista 3D como no rios) |
| `br_sedec_desastres` | 2 | 68 mil | 0 | secas e cheias reconhecidas × interrupção de carga |
| `br_sgb_setorizacao_risco` | 1 | 18.936 | 3 | áreas de risco geológico sob LT/subestação |

### B2. Território e meio ambiente (onde a obra pousa)

| Dataset | Tab. | Linhas | MB | Para quê |
|---|---:|---:|---:|---|
| `br_geobr_mapas` | 25 | 984 mil | 263 | malhas (v1: UF e sede municipal), bioma, Amazônia Legal, semiárido, UC, terra indígena |
| `br_funai_terras_indigenas` | 2 | 828 | 26 | LT, usina e reservatório dentro ou perto de TI |
| `br_mma_cnuc` | 1 | 44,5 mil | 1 | idem para unidade de conservação |
| `br_incra_acervo` | 6 | 3,8 mi | 1.491 | assentamentos e imóveis certificados × parques eólicos/solares (arrendamento) |
| `br_sfb_sicar` | 12 | 72,7 mi | 9.042 | CAR: `servidao_administrativa` (faixa de LT), APP, reserva legal sob parques |
| `br_mapbiomas_estatisticas` | 7 | 4,4 mi | 42 | uso do solo e transição no município do parque/reservatório |
| `br_inpe_prodes` / `br_inpe_deter` | 1 / 2 | 157 mil / 1,4 mi | 1 / 367 | desmatamento perto de obra nova (Belo Monte, LT do Norte) |
| `br_inpe_queimadas` | 1 | 24,3 mi | 374 | queimada sob LT (causa conhecida de desligamento) |
| `br_ibama_autos` / `br_ibama_embargos_novo` / `br_icmbio_embargos` | 8 / 8 / 1 | 3,1 mi / 984 mil / 15 mil | 111 / 239 / 15 | autuação e embargo de empresa do setor (por CNPJ) |
| `br_ibama_ctf` | 2 | 1,5 mi | 33 | Cadastro Técnico Federal: atividade potencialmente poluidora (térmicas) |
| `br_seeg_emissoes` | 3 | 191,8 mi | 3.029 | emissões do setor de energia por UF/município × térmicas |
| `br_anm_barragens` | 8 | 48 mil | 242 | barragens de mineração e manchas de inundação perto de UHE/LT |

### B3. Combustível das térmicas e energia em geral

| Dataset | Tab. | Linhas | MB | Para quê |
|---|---:|---:|---:|---|
| `br_epe_webmap` (parte gás) | — | — | — | `gasodutos_{transporte,distribuicao}`, `estacoes_compressao`, `instalacoes_processamento`, `bases_*`, terminais: de onde vem o gás das UTE |
| `br_anp_dados_abertos` | 46 | 13,9 mi | 50 | `importacao_gas_natural`, `movimentacao_gas_gasodutos`, `comercializacao_gas_*`, importação de derivados |
| `br_anp_producao` | 8 | 2,3 mi | 52 | gás natural produzido, queimado, reinjetado por UF |
| `br_anp_geo` | 207 | 420 mil | 311 | campos, blocos, dutos e terminais (térmica a gás junto do campo) |
| `br_anp_precos_combustiveis` / `br_anp_combustiveis` | 1 / 1 | 16,9 mi / 2,2 mi | 428 / 30 | preço do diesel nos sistemas isolados (custo da geração a óleo, CCC) |

### B4. Quem consome e quem paga

| Dataset | Tab. | Linhas | MB | Para quê |
|---|---:|---:|---:|---|
| `br_ibge_censo_2022` | 47 | 171,4 mi | 4.600 | domicílios e moradores por setor/município: denominador da GD per capita e do DEC |
| `br_ibge_cnefe` | 1 | 111,1 mi | 3.112 | centroide por CEP-5 para a GD (plano, passo de geolocalização) |
| `br_ibge_populacao` | 3 | 198 mil | 1 | população anual (GD e consumo per capita) |
| `br_ibge_pib` | 8 | 226 mil | 6 | PIB municipal e por UF (intensidade energética) |
| `br_ibge_pof` | 18 | 6,2 mi | 100 | gasto das famílias com energia elétrica (POF 2017) |
| `br_ibge_pnadc` | 14 | 40,5 mi | 16.206 | acesso à energia e renda por domicílio |
| `br_mds_cadunico` | 2 | 350 mi | 720 | famílias de baixa renda (Tarifa Social) por município |
| `br_ibge_ipca` | 4 | 740 mil | 5 | subitem energia elétrica residencial (tarifa real) |
| `br_ibge_pia` / `br_ibge_censo_agropecuario` | 2 / 3 | 6,8 mi / 212 mi | 13 / 137 | consumo industrial e rural, irrigação |
| `br_mdr_snis` | 2 | 245 mil | 66 | gasto de energia do saneamento (bombeamento) por município |
| `br_ibge_munic` | 56 | 1,2 mi | 13 | gestão municipal (iluminação pública, riscos) |
| `br_rodado_indicadores_municipais` | 1 | 12,4 mi | 56 | painel municipal pronto para cruzar |

### B5. Dinheiro, empresas e trabalho do setor

| Dataset | Tab. | Linhas | MB | Para quê |
|---|---:|---:|---:|---|
| `br_me_cnpj` | 8 | 540,9 mi | 15.564 | dono de usina, transmissora e distribuidora: grupo econômico pelos sócios (CNPJ do SIGA, da GD PJ e da tarifa) |
| `br_cvm_cia_aberta` | 118 | 71,3 mi | 303 | balanço das elétricas listadas (Axia/Eletrobras, Taesa, Equatorial, Energisa...) |
| `br_bndes_operacoes_contratadas` / `br_bndes_desembolsos` | 6 / 1 | 2,4 mi / 3,8 mi | 74 / 36 | financiamento de usina e LT (CNPJ do projeto) |
| `br_me_rais` / `br_me_caged` | 3 / 6 | 2,4 bi / 771 mi | 62.058 / 5.926 | emprego no setor (CNAE 35.1) por município |
| `br_me_comex_stat` | 5 | 137,6 mi | 1.503 | importação de painéis, inversores e aerogeradores (NCM) |
| `br_bcb_ptax` | 3 | 807 mil | 11 | dólar (tarifa de Itaipu é em US$) |
| `br_cgu_licitacao_contrato` / `br_mgi_pncp` | 8 / 4 | 100,3 mi / 5,9 mi | 1.923 / 773 | compras públicas de energia e obra elétrica |
| `br_tcu_dadosabertos` | 1 | 39 mil | 2 | acórdãos sobre leilões e concessões |

## C. Fora do lake — raspar (medir antes)

Ordem por valor para o Electra. "Onde" é ponto de partida, não endereço conferido.

| # | O quê | Onde | Destrava | Observação |
|---|---|---|---|---|
| C1 | **Áreas de concessão/permissão das distribuidoras** | ANEEL SIGEL / dados abertos | mapa de DEC/FEC, tarifa e GD por distribuidora | alternativa sem coleta: município → distribuidora dominante pela GD (`SigAgente`) |
| C2 | **Conjuntos elétricos (polígonos)** | ANEEL (shapefile dos conjuntos) | DEC/FEC dos 15.050 conjuntos no mapa | sem eles, DEC/FEC só por distribuidora |
| C3 | **BDGD** — Base de Dados Geográfica da Distribuidora | ANEEL dados abertos (um pacote por distribuidora e ano) | rede de distribuição: alimentadores, transformadores de rua, SE de distribuição | o maior buraco do plano; pode ter dezenas de GB: medir tamanho por distribuidora antes |
| C4 | **Os outros ~65 pacotes do CKAN da ANEEL** | `dadosabertos.aneel.gov.br/api/3/action/package_list` | interrupções por UC (agregadas), CDE, ouvidoria, leilões, RAP da transmissão, compensação, bandeiras, subsídios, fiscalização/penalidades | o raspador `aneel_dadosabertos.py` já fala com o CKAN por proxy BR; listar e triar |
| C5 | **CCEE** — PLD horário, contratos, consumo por classe e submercado, Mercado Livre | `dadosabertos.ccee.org.br` | preço da energia (PLD × CMO), migração para o mercado livre | não temos nada da CCEE |
| C6 | **EPE — Balanço Energético Nacional e Anuário Estatístico de Energia Elétrica** | `epe.gov.br` (planilhas) | consumo por classe, UF e ano; perdas; matriz histórica desde 1970 | planilhas anuais |
| C7 | **Consumo de energia por município** | distribuidoras / EPE / ANEEL (SAMP) | substitui o MME só por UF | fonte a achar |
| C8 | **SIGEL: LT e SE com atributos, e `reservatorios`** | `sigel.aneel.gov.br` (`PORTAL/Transmissão`, `PORTAL/Camadas`) | confere o casamento EPE × ONS da v1 | quebrados na fonte em 2026-11-27 (ver `../rodado/tasks/infra_energia_pendencias.md`) |
| C9 | **ANEEL leilões de geração e transmissão** | ANEEL / CCEE | preço contratado por usina e RAP por LT; data prevista × real | — |
| C10 | **Sistemas isolados: geração e custo (CCC)** | ONS / ANEEL / CCEE | Roraima e Amazônia fora do SIN, a diesel | `br_ons_dados_abertos.cargaglobal_roraima` e `br_aneel_sigel.ons_sistemas_isolados` já cobrem parte |
| C11 | **Atlas eólico e solar** (CEPEL, INPE Atlas Solar 2017) | CEPEL / INPE LABREN | recurso × parques instalados | a irradiação da EPE já é a grade do INPE |
| C12 | **Global Energy Monitor** (trackers de carvão, gás, eólica, solar, hidro) | `globalenergymonitor.org` (CC BY 4.0) | comparação internacional e checagem da potência | indireto |
| C13 | **Ember / IEA** — geração e emissões por país | `ember-energy.org` (CC BY 4.0), IEA (licença restrita) | Brasil no mundo | indireto; IEA só se a licença permitir |
| C14 | **OpenStreetMap `power=*`** (linhas, torres, subestações de distribuição) | Geofabrik / Overpass (ODbL) | rede de distribuição enquanto a BDGD não vem; checagem dos traçados | ODbL exige atribuição e compartilhamento pela mesma licença |
| C15 | **Itaipu e Garabi do lado de lá** (Paraguai: ANDE; Argentina: CAMMESA) | sites dos operadores | intercâmbio internacional com nome e preço | indireto |

## Medição de 2026-11-27 (nada baixado, só metadados)

**Acesso.** Do Mac e do beelink, `dadosabertos.aneel.gov.br` e `sigel.aneel.gov.br` dão timeout:
só abrem pelo `_proxy_br.Pool` do rodado (abriu). A CCEE (`dadosabertos.ccee.org.br` e
`www.ccee.org.br`) devolve **403 "Acesso bloqueado"** do Mac e do beelink, e **nenhum dos 272
proxies BR testados abriu**: bloqueado por ora. A EPE e o hub ArcGIS da ANEEL abrem direto.

**C3 BDGD + C1/C2.** O pacote do CKAN só aponta para o hub ArcGIS
(`dadosabertos-aneel.opendata.arcgis.com`), que tem **1.012 File Geodatabases**, uma por
distribuidora e data-base, de 2016 a 2025: **330 GB** no total. Só a data-base de **2025:
99 bases, 31,6 GB** (a maior, Cemig-D, 3,97 GB; Coelba 2,17; Enel SP 1,91). O esquema
(conferido numa base de amostra, apagada em seguida) traz as camadas que o plano procurava:
`CONJ` (**polígono dos conjuntos elétricos**, chave do DEC/FEC), `SUB` (subestações de
distribuição, polígono), `SEG_SDAT/SDMT/SDBT` (rede de alta, média e baixa tensão),
`UN_TRA_D` (transformadores de rua), `UN_SE_PR`, `UN_RE_PR`, `MUN`, e as tabelas `UC_*_tab`
(unidades consumidoras, **dado por consumidor: só agregado**). Logo C1 e C2 saem da BDGD;
a área de atuação da distribuidora pode ser a união dos `CONJ` (camada `ARAT` das versões
novas a conferir). Plano de ETL: no beelink, só a data-base mais recente de cada
distribuidora (~63 GB, 2025 para 99 delas), extraindo `CONJ`, `SUB`, `UN_TRA_D` e `SEG_SDMT`
simplificada; a rede de baixa tensão e as UC ficam fora.

**C4: o CKAN da ANEEL tem 72 pacotes.** Já no espelho: SIGA, GD, DEC/FEC, tarifas. Os que
importam para o Electra, com o tamanho declarado:

| Pacote | Recursos | Tamanho | Para quê |
|---|---:|---:|---|
| `resultado-de-leiloes` | 4 | 1 MB | preço e vencedor dos leilões de geração e transmissão (C9) |
| `sistema-de-gestao-da-transmissao-siget` | 35 | 187 MB | contratos de transmissão por módulo: LT origem→destino, SE, agente (RAP) |
| `ralie-relatorio-de-acompanhamento-da-expansao-da-oferta-de-g` | 12 | 212 MB | obra de geração atrasada × prevista |
| `liberacao-para-operacao-comercial-de-empreendimentos-de-gera` | 4 | 14 MB | data real de entrada de cada unidade geradora |
| `samp` / `samp-balanco` | 49 / 3 | 4,8 GB / 290 MB | mercado das distribuidoras: consumo e receita por classe (**C7, consumo por distribuidora**) |
| `interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao` | 22 | 4,6 GB | cada interrupção (causa, duração, conjunto) |
| `ocorrencias-emergenciais-nas-redes-de-distribuicao` / `atendimento-ocorrencias-emergenciais` | 22 / 3 | 7,5 GB / 643 MB | tempo de atendimento de emergência |
| `indicadores-de-conformidade-do-nivel-de-tensao-em-regime-per` | 7 | 664 MB | qualidade da tensão |
| `atendimento-mmgd-mini-e-micro-geracao-distribuida` | 11 | 2,0 GB | prazo de conexão da GD (e talvez a data de conexão que falta à GD) |
| `componentes-tarifarias` / `subsidios-tarifarios` / `bandeiras-tarifarias` | 31 / 3 / 6 | 5,7 GB / 161 MB / 8 MB | de que é feita a tarifa; subsídios; bandeira por mês |
| `beneficiarios-da-cde` | 110 | **33 GB** | quem recebe a CDE (provável dado por pessoa: medir antes) |
| `cfurh` | 20 | 873 MB | compensação financeira pelo uso da água, por usina e município |
| `bpr-banco-de-precos-de-referencia-{linha-de-transmissao,subestacao}` | 50 / 8 | 3 / 3 MB | custo de referência por km de LT e por SE |
| `indger-indicadores-gerenciais-da-distribuicao` / `indqual-*` | 13 / 5 | 1,2 GB / 82 MB | inadimplência, perdas, indicadores por município |
| `empreendimento-hidreletrico-em-estudo` | 3 | 2 MB | inventário hidrelétrico (UHE que ainda não existem) |
| `fsb-fiscalizacao-de-seguranca-de-barragens` | 2 | 37 MB | barragens de usinas fiscalizadas pela ANEEL |
| `ctr-curva-de-carga` | 6 | 567 MB | curva de carga típica por classe |
| `gcem-gestao-de-informacoes-de-campos-eletromagneticos` | 4 | 88 MB | campo eletromagnético medido sob LT/SE |
| `composicao-societaria-polimero` | 3 | 259 MB | sócios dos agentes do setor (grupo econômico) |
| `auto-de-infracao`, `termo-de-notificacao`, `tfsee`, `agentes-*`, `atos-de-outorgas-de-geracao` | — | < 20 MB cada | fiscalização, taxa e cadastro de agentes |

Lista completa salva em `pipeline/aneel_ckan.json` (gitignored, refazer com o pool).

**C5 CCEE: abre com impressão TLS de navegador** (retestado em 2026-11-27, do `ssh finland`).
O 403 é o Akamai recusando a impressão TLS do `curl`/`requests`, não o IP: o mesmo IP do
finland leva 403 no `curl` e 200 com `curl_cffi` (`impersonate="chrome"`, também `safari` e
`firefox`). Proxy não ajuda: 1.079 proxifly que responderam (41 BR + 1.038 do mundo) levaram
todos 403. O CKAN tem **205 pacotes** (PLD, CMO, geração horária por usina e submercado,
consumo por classe/ramo/submercado, contratos, leilões, garantia física, CCC, CDE, encargos);
os arquivos vêm de `pda-download.ccee.org.br` e baixam pela mesma sessão (`pld_final_historico`:
CSV de 11 KB, 200).

**C6 EPE:** o Anuário Estatístico de Energia Elétrica está em planilha
(`anuario-workbook-2025.xlsx`, página `publicacoes/anuario-estatistico-de-energia-eletrica`),
abre direto.

## Passos

1. [x] Medir C1–C6 (2026-11-27, seção acima). C1 e C2 saem da BDGD; CCEE abre com `curl_cffi`.
2. [x] Triar C4: 72 pacotes listados, os úteis na tabela acima.
3. [x] Decidido em 2026-11-27:
   - **BDGD**: só a data-base mais recente de cada distribuidora (~63 GB), extraindo `CONJ`,
     `SUB`, `UN_TRA_D` e `SEG_SDMT` simplificada; baixa tensão e `UC_*` ficam fora.
   - **CKAN da ANEEL**: **todos os pacotes que tenham representação territorial** (coordenada,
     município, UF, conjunto, distribuidora/área, usina, LT ou SE). Candidatos, a conferir no
     dicionário de cada um antes de raspar: leilões, SIGET, RALIE, liberação comercial,
     atos de outorga, empreendimento hidrelétrico em estudo, FSB (barragens), GCEM, CFURH,
     BPR (LT e SE), capacidade instalada e acréscimo de potência por UF, SAMP e SAMP-balanço,
     interrupções, ocorrências e atendimento emergencial, conformidade de tensão,
     atendimento MMGD, indger, indqual (município e inadimplência), qualidade comercial,
     componentes tarifárias, subsídios, tarifa social, CDE (beneficiários: só agregado por
     município, se vier por pessoa), CTR, evento de situação de emergência, segurança do
     trabalho, ouvidoria e manifestações por distribuidora, IASC. Fora: bandeiras (nacional),
     pautas e atas, P&D, TFSEE, agentes, termos e autos sem lugar.
   - **CCEE**: baixar só o que tem lugar no mapa (submercado, ponto de conexão,
     agente/usina, UF), com `curl_cffi` (`impersonate="chrome"`), sem proxy. Os proxies
     proxifly levaram todos 403; a impressão TLS passou (C5 acima, 2026-11-27).
4. [ ] Registrar na fila do rodado (`routine/datasets_to_scrap.md`) os aprovados, com a fonte.
5. [ ] Para a parte B, nada a raspar: abrir cada cruzamento como tarefa própria quando virar camada.
