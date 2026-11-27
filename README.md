# Electra — Brazil’s power system, mapped

**[rafapolo.github.io/electra](https://rafapolo.github.io/electra/)** · English by default, Portuguese with
[`?lang=pt`](https://rafapolo.github.io/electra/?lang=pt) or the PT/EN switch.

![Electra](design/readme.jpg)

Where Brazil’s power comes from, where it flows and where it arrives: 6,792 power plants in
operation (220.9 GW) by source and capacity, 2,243 transmission-line routes, 907 substations,
planned projects, rooftop solar in 5,561 municipalities, monthly generation per plant since
2000 and the operation of the interconnected grid (load, generation by source, reservoirs,
marginal cost, wind and solar curtailment, international exchange). Open data from ANEEL, ONS,
EPE and IBGE. One self-contained HTML file.

**[2-minute tour](https://rafapolo.github.io/electra/?tour=)** — thirteen cinematic scenes with generated music (the 60 Hz hum
of the grid grows as the camera nears the high-voltage lines), each fact checked twice
against the data ([`design/tour.md`](design/tour.md)).

---

## Electra — a energia elétrica do Brasil (pt-BR)

Mapa interativo do sistema elétrico brasileiro: **de onde vem a energia, por onde ela passa e
onde ela chega**. Uma página HTML autocontida, com os dados embutidos.

**Estado: v1 no ar** (2026-11-27) em https://rafapolo.github.io/electra/; `index.html`, 1,4 MB.
Mapa com 6.792 usinas em operação (220,9 GW) por fonte e potência, 2.243 traçados de linhas de
transmissão (1.805 casados ao cadastro do ONS, que dão traçado a 96% das 1.875 linhas ativas dele), 907 subestações, as obras planejadas da EPE e a geração
distribuída de 5.561 municípios. A ficha da usina traz a geração mensal verificada pelo ONS
desde 2000 e o fator de capacidade. O painel **Operação do sistema** mostra, por subsistema,
carga e geração por fonte, reservatórios, custo marginal, corte de eólica e solar e
intercâmbio internacional, mês a mês desde 2000. Busca por usina, subestação ou município; tema escuro; o mapa inclina e gira em vista panorâmica (sem relevo).

Das 22,8 mil "usinas" do cadastro da ANEEL, 16.033 são sistemas solares individuais de até
10 kW em casas isoladas (registrados com o nome do morador): no mapa eles vão somados por
município e fonte, sem nome; usina ≤ 100 kW em nome de pessoa física sai sem o proprietário.

```bash
cd pipeline
python3 baixa_base.py && python3 baixa_usinas.py && python3 baixa_rede.py
python3 baixa_geracao.py && python3 baixa_gd.py && python3 baixa_sin.py   # ~1 min, agregado no beelink
python3 monta_pagina.py                              # escreve ../index.html (zopfli se houver)
cd .. && bun install && bun run build                # dist/: HTML, CSS e JS minificados, sw.js, ícones, og.jpg
```

Publicação: `.github/workflows/deploy.yml` roda o `bun run build` a cada push em `main` e
sobe o `dist/` para o GitHub Pages (molde do `../cantography`). O service worker guarda a
página com o nome do commit, então cada deploy é baixado uma vez. Idioma padrão: inglês;
`?lang=pt` ou o seletor PT/EN trocam tudo ao vivo (`pipeline/i18n.js`).

Ainda não estão no mapa: a distribuição (DEC/FEC dos conjuntos elétricos, tarifas das
distribuidoras, Luz para Todos, consumo por município) e a rede de distribuição (BDGD).
