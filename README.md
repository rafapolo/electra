# Electra — a energia elétrica do Brasil

Mapa interativo do sistema elétrico brasileiro: **de onde vem a energia, por onde ela passa e
onde ela chega**. Irmão do [`../rios-do-brasil`](../rios-do-brasil): página HTML autocontida,
dados embutidos, abre por `file://`.

**Estado: v1 no ar localmente** (2026-11-27): `index.html`, 1,5 MB, abre por `file://`.
Mapa com 6.792 usinas em operação (220,9 GW) por fonte e potência, 2.243 traçados de linhas de
transmissão (1.805 casados ao cadastro do ONS, que dão traçado a 96% das 1.875 linhas ativas dele), 907 subestações, as obras planejadas da EPE e a geração
distribuída de 5.561 municípios. A ficha da usina traz a geração mensal verificada pelo ONS
desde 2000 e o fator de capacidade. O painel **Operação do sistema** mostra, por subsistema,
carga e geração por fonte, reservatórios, custo marginal, corte de eólica e solar e
intercâmbio internacional, mês a mês desde 2000. Busca por usina, subestação ou município; tema claro/escuro.

Das 22,8 mil "usinas" do cadastro da ANEEL, 16.033 são sistemas solares individuais de até
10 kW em casas isoladas (registrados com o nome do morador): no mapa eles vão somados por
município e fonte, sem nome; usina ≤ 100 kW em nome de pessoa física sai sem o proprietário.

```bash
cd pipeline
python3 baixa_base.py && python3 baixa_usinas.py && python3 baixa_rede.py
python3 baixa_geracao.py && python3 baixa_gd.py && python3 baixa_sin.py   # ~1 min, agregado no beelink
python3 monta_pagina.py                              # escreve ../index.html
```

## O que vai ter (o plano inteiro; a v1 cobre a primeira parte)

- **22.829 usinas** em operação (220,8 GW) por fonte e potência, e **4,69 milhões** de
  instalações de geração distribuída (54,4 GW) agregadas por município e prefixo de CEP
- **1.875 linhas de transmissão** da rede básica (196.932 km), **909 subestações** e
  **1.834 transformadores** (471 GVA), mais as obras planejadas
- Séries do ONS: geração horária por usina desde 2000, carga, reservatórios, custo marginal,
  corte de eólica e solar, intercâmbio internacional
- Distribuição: DEC/FEC de 15.050 conjuntos, tarifas de 116 distribuidoras, Luz para Todos

## Os dados moram em `../rodado`

Como no rios-do-brasil, este repo não guarda dados: tudo vem do data lake de Parquet no
`beelink`, gerenciado por `../rodado`, por SQL no DuckDB remoto (sempre `-readonly`).

## Tarefas

- [`tasks/plataforma.md`](tasks/plataforma.md) — o plano: contagens de cada entidade,
  cobertura de geolocalização medida, o que falta coletar e os passos
- [`tasks/etl-datasets.md`](tasks/etl-datasets.md) — todos os datasets ligados direta e
  indiretamente à energia: o que já está no lake e o que falta raspar
