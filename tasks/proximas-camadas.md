# Próximas camadas do Electra

Aberto em 2026-11-27, ao fechar a v1 (`done/plataforma-v1.md`, onde estão as contagens e a
cobertura medidas). Aqui só o que ficou de fora do mapa. A coleta de dados novos (BDGD,
pacotes do CKAN da ANEEL, CCEE) está em `etl-datasets.md`; isto é o que se faz com o que já
está no lake ou vai chegar por lá.

## Distribuição (o terço do plano que não entrou na v1)

- [ ] **DEC/FEC por conjunto** (15.050 conjuntos, 2000–2026, `br_aneel_dadosabertos.indicadores_continuidade`):
  depende dos polígonos `CONJ` da BDGD (`etl-datasets.md`). Ler a gotcha
  `dec_fec_mensal_e_ponderado` antes: o anual é a soma de 12 meses ponderada por `NumCon`.
- [ ] **Tarifas** das 116 distribuidoras (`tarifas_homologadas`; gotcha
  `tarifas_duas_bases_e_duas_unidades`): pede a área de concessão; sem ela, município →
  distribuidora dominante pela GD (`SigAgente`).
- [ ] **Luz para Todos** (3,88 mi domicílios, 5.438 municípios, 2004–2026): já casa por
  `id_municipio`; camada de município como a GD.
- [ ] **Consumo por município** (hoje só UF no MME): SAMP da ANEEL por distribuidora (ver `etl-datasets.md`).

## Rede e usinas

- [ ] Transformadores (1.834, 471 GVA) e controle reativo (1.521) só aparecem somados na ficha
  da subestação: decidir se viram camada.
- [ ] Subestações ONS × EPE (`subestacoes_existente`) por nome + distância; a v1 usa só o ONS.
- [ ] Parques eólicos (`eol_poligonos_parque`) e os 16.993 aerogeradores no zoom alto.
- [ ] Os 7 CEG do ONS que não casam com o SIGA; 91 dos 531 com série horária não estão em operação no SIGA.
- [ ] Chave CEG com SIGEL e EPE (gotcha `ceg_chave_com_siga`).
- [ ] GD por CEP-5 (centroide do CNEFE, 95% casa) no zoom alto, nunca ponto por unidade consumidora.
- [ ] GD → subestação por `NomSubEstacao` (só 2.938 têm coordenada).
- [ ] Pedidos de acesso (gerador, distribuidor, consumidor) → subestação: medir casamento por nome.
- [ ] Interrupções de carga (8.389): achar a subestação no texto; senão por UF.
- [ ] Pontes com o rios-do-brasil: os 162 reservatórios do SIN e as barragens das UHE.

## Emissões da geração (SEEG × mapa, conferido em 2026-11-27)

`br_seeg_emissoes.municipio` (coleção 14.0), recorte `gas='2'`, `tipo='2'`,
`atividade_economica='5'` (geração de eletricidade), `emissao_ar5`; a categoria `'10'` é o
serviço público (o resto do recorte é produção de combustíveis, autoprodução industrial e
comercial). Ler a gotcha `gas_gtp_e_gwp_repetem_inventario` antes.

- **Ano:** serviço público × geração fóssil das usinas do mapa (série ONS de `geracao.json`,
  classes GAS/OLEO/CARV/OUT): correlação 0,991 em 2015–2024, fator estável de 0,57 a
  0,67 t CO₂e/MWh. 2021 (seca) 57,6 Mt / 96,5 TWh; 2022 21,6 Mt / 33,2 TWh; 2024 26,2 Mt / 42,0 TWh.
  2025 dá 0,57 (coleção talvez preliminar).
- **Município (2024):** 117 municípios emitem no SEEG; 96 têm usina fóssil no mapa e somam
  99,8% dos 26,2 Mt (os outros 21: 0,06 Mt). Correlação 0,91 com a geração ONS e 0,56 com a
  potência. Fatores: Candiota 1,44 (carvão), Capivari de Baixo/Jorge Lacerda 0,95, Manaus 0,56,
  Santo Antônio dos Lopes 0,53, Macaé/Duque de Caxias/Pecém/Açu 0,34–0,41 (gás).
- **Diferenças explicadas:** 585 municípios com fóssil no mapa (6,3 GW) sem emissão de serviço
  público são autoprodução industrial (Barcarena, Volta Redonda, Serra: o SEEG põe em
  "Industrial") ou térmica parada (Uruguaiana 640 MW e Porto Velho 355 MW com 0 TWh em 2024).
  Sistemas isolados (Cruzeiro do Sul, 172 kt) emitem no SEEG mas não têm série no ONS.

Usos (feitos em 2026-11-28, commit `18d2e4e`):

- [x] Ficha da usina: emissão estimada (geração ONS × fator do município pelo SEEG) e t/MWh.
- [x] Painel do sistema: série anual de emissões ao lado da geração térmica.
- [x] Tour: a seca de 2021 em emissões (33,0 → 57,6 Mt de 2020 para 2021), junto do corte e do risco de preço.
