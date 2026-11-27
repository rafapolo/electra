# CLAUDE.md

## O que é

`index.html` — mapa autocontido do sistema elétrico brasileiro (usinas, transmissão,
subestações, obras planejadas, geração distribuída), irmão do `../rios-do-brasil`. MapLibre GL
4.7.1 vendorizada em `pipeline/vendor/` e dados embutidos em gzip+base64; **abrir por `file://`
é requisito**. Nada pede à rede: estilo sem `glyphs`, `sprite` nem ladrilhos.

## Como monta

`pipeline/baixa_*.py` leem o lake do beelink (`lake.py`: SQL por stdin no DuckDB remoto,
`-readonly`, já com `LOAD spatial` e `geometry_always_xy = true`) e escrevem JSON
intermediário (gitignored). `monta_pagina.py` troca os marcadores `/*__X__*/` de
`pipeline/template.html` e escreve `../index.html`. **Edite o template, nunca o `index.html`.**
Cada script imprime as contagens de conferência; compare com `tasks/done/plataforma-v1.md`
(seção "v1"), que tem os números medidos.

Português em nomes, comentários e commits (`type: descrição em minúscula`).

## Build, idioma e celular

- `bun run build` (`scripts/build.js`, molde do `../cantography`) minifica o `index.html` para
  `dist/` — tira os blobs base64 antes do minificador e os devolve intactos —, minifica o
  `sw.js` com o cache nomeado pelo commit e copia ícones, manifest e `og.jpg`. O workflow do
  Pages publica o `dist/`. O `index.html` da raiz continua sendo o produto versionado.
- Os blobs são comprimidos com zopfli no `monta_pagina.py` (cai para gzip -9 sem o módulo).
- Só usinas, rede e contorno descomprimem antes do primeiro quadro; série por usina, GD e SIN
  abrem sob demanda (`precisaGer/precisaGd/precisaSin`) ou no ocioso depois do mapa pronto.
- **Todo texto de interface mora em `pipeline/i18n.js`** (PT e EN; chave ausente no EN cai no
  PT). Marcação estática usa `data-t` (texto), `data-tp` (placeholder) e `data-ta`
  (aria-label); JS usa `t('chave', …)`. Número e data seguem `LOC` (`pt-BR`/`en-US`). Padrão:
  inglês; `?lang=pt` ou a escolha guardada (`electra-lingua`) trocam. Texto novo sem as duas
  línguas é bug. Nome vindo da fonte (usina, município, dono) não se traduz; combustível do
  SIGA sim (`COMB_EN`).
- Celular (≤ 720 px): o painel lateral, a ficha e o painel do sistema viram folhas de baixo
  com área segura, `dvh`/`--vvh` e campo de 16 px; toque com alvo de 14 px e sem dica.
- `og.jpg` sai do chromium embutido do Playwright a 1200 × 630 (nunca o Chrome instalado).

## Armadilhas

- **Privacidade**: nada por pessoa sai do lake. A GD é agregada por município no beelink (sem
  CPF/CNPJ, titular nem CEP). No SIGA, registros ≤ 10 kW de distribuidora em regime "(REG)"
  são sistemas solares em casas, com o nome do morador e a coordenada da casa: o
  `baixa_usinas.py` os soma por município (`ap=2`, `q` = quantidade). Não desfaça.
- **CEG**: compare só letras e dígitos, 14 primeiros (SIGA `.1`, ONS `.01`, SIGEL sem pontos).
- **Série do ONS**: "conjuntos de usinas" vêm com `ceg='-'` e não casam com usina; Itaipu é
  medida inteira (14 GW) enquanto a ANEEL tem só a parte brasileira (7 GW) — a ficha não
  calcula fator de capacidade quando a série passa 10% da potência ANEEL.
- **LT**: o ONS abrevia nome de subestação ("S.JOAO PIAUI II"); o casamento com o traçado EPE
  tenta o nome e depois as pontas (≤ 10 km das SE de/para, mesma tensão).
- **Séries do SIN** (`baixa_sin.py`): `trim(id_subsistema)`; a linha 'SIN' do balanço já é o
  total; restrição de eólica/solar é de meia hora (MWh = soma ÷ 2). O script imprime a
  conferência de 2025 contra a gotcha.
- Gotchas do lake: `../rodado/docs/context/gotchas/br_{aneel_dadosabertos,ons_dados_abertos,epe_webmap,aneel_sigel}.yml`.

## Verificação

Sem testes automatizados ainda. Conferência visual pelo skill `terminal-browser`
(`terminal-browser open ./index.html --split right`); a ficha abre por endereço:
`#usina/<CodCEG>`, `#usina/~<índice>` (agregado), `#lt/<i>`, `#se/<i>`, `#gd/<i>`; `?sistema=1` abre o
painel de operação.
