# CLAUDE.md

## O que é

`index.html` — mapa do sistema elétrico brasileiro (usinas, transmissão,
subestações, obras planejadas, geração distribuída), irmão do `../rios-do-brasil`. MapLibre GL
4.7.1 vendorizada em `pipeline/vendor/`; os dados ficam em `dados/<nome>.<hash8>.json.gz` (zopfli,
o hash do conteúdo no nome, para cache longo) e a página os busca por `fetch`. **Só roda servida
por HTTP** (GitHub Pages; decidido em 2026-11-27, `file://` deixou de ser requisito). Nada pede a
outro domínio: estilo sem `glyphs`, `sprite` nem ladrilhos.

## Como monta

`pipeline/baixa_*.py` leem o lake do beelink (`lake.py`: SQL por stdin no DuckDB remoto,
`-readonly`, já com `LOAD spatial` e `geometry_always_xy = true`) e escrevem JSON
intermediário (gitignored). `monta_pagina.py` troca os marcadores `/*__X__*/` de
`pipeline/template.html`, escreve `../index.html` e refaz `../dados/` (apaga e grava de novo, com a
lista dos arquivos no `<script id="dados">`). **Edite o template, nunca o `index.html`.**
Cada script imprime as contagens de conferência; compare com `tasks/done/plataforma-v1.md`
(seção "v1"), que tem os números medidos.

Português em nomes, comentários e commits (`type: descrição em minúscula`).

## Build, idioma e celular

- `bun run build` (`scripts/build.js`, molde do `../cantography`) minifica o `index.html` para
  `dist/` (a fonte base64 sai antes do minificador e volta intacta), copia `dados/`, minifica o
  `sw.js` com o cache nomeado pelo commit e copia ícones, manifest e `og.jpg`. O workflow do
  Pages publica o `dist/`. O `index.html` e o `dados/` da raiz são o produto versionado.
- O `.gz` é zopfli (cai para gzip -9 sem o módulo). O Pages o serve como `application/gzip`, sem
  `Content-Encoding`: a página abre com `DecompressionStream` e lê direto se o primeiro byte não
  for `0x1f`. O service worker guarda `dados/` num cache à parte (`electra-dados`) que atravessa
  deploys.
- A fonte mono também é arquivo (`dados/mono.<hash>.woff2`, preload). Usinas, rede e contorno vão com
  `fetchpriority=high`; o resto com `priority: 'low'`, e com `saveData` ou rede 2g/3g o ocioso não
  adianta nada. O mapa desenha a no máximo 2× (`pixelRatio`), mesmo em tela 3×.
- Dados novos (2026-11-27): `baixa_sin.py` também lê a CCEE (PLD, amplitude diária do PLD horário,
  mercado livre), a PTAX (US$ no inglês, mês a mês) e o SEEG (emissões anuais); `baixa_ccee.py`
  escreve `ccee_usinas.json` (garantia física, CVU, leilões vivos, CCC, emissão estimada) para a ficha.
  Preço em US$ só no inglês; no português, R$.
- Só usinas, rede, contorno e a MapLibre vêm antes do primeiro quadro (com `<link rel=preload>`);
  série por usina, GD e SIN baixam sob demanda (`precisaGer/precisaGd/precisaSin`) ou no ocioso
  depois do mapa pronto.
- **Todo texto de interface mora em `pipeline/i18n.js`** (PT e EN; chave ausente no EN cai no
  PT). Marcação estática usa `data-t` (texto), `data-tp` (placeholder) e `data-ta`
  (aria-label); JS usa `t('chave', …)`. Número e data seguem `LOC` (`pt-BR`/`en-US`). Padrão:
  inglês; `?lang=pt` ou a escolha guardada (`electra-lingua`) trocam. Texto novo sem as duas
  línguas é bug. Nome vindo da fonte (usina, município, dono) não se traduz; combustível do
  SIGA sim (`COMB_EN`).
- Celular (≤ 720 px): o painel lateral, a ficha e o painel do sistema viram folhas de baixo
  com área segura, `dvh`/`--vvh` e campo de 16 px; toque com alvo de 14 px e sem dica.
- `og.jpg` sai do chromium embutido do Playwright a 1200 × 630 (nunca o Chrome instalado).

## Tour

`?tour=` (ou `?tour`, `?tour=1`; idioma padrão), `?tour=en` ou `?tour=pt` (escolhem o idioma), ou o botão ▶ Tour. Roteiro em `design/tour.json` (EN e PT por cena), injetado pelo
`monta_pagina.py` no marcador `/*__ROTEIRO__*/`; o motor é `pipeline/tour.js` (marcador
`/*__TOUR__*/`, dentro da IIFE). **Os números e frases foram conferidos por duas vias em
`design/tour.md`: só as câmeras se ajustam**, olhando capturas (`window.tourCena(i)` põe a cena
i parada; `window.tourCamera()` lê a câmera). A duração sai da frase (1,5 s + 65 ms por
caractere, entre 7 e 16 s): hoje 108 s em PT e 110 s em EN (11 cenas), teto de 2 min. Preço no EN em US$ (PTAX). Durante o tour a inclinação vai a 60°,
os círculos deitam no chão (`circle-pitch-alignment: map`) e crescem; Esc devolve camadas,
fontes, painel e câmera. `?rapido=N` acelera o relógio. Uma barra só cobre o tour inteiro
(`inicioDe`/`total`), com marcas nas viradas de cena e o tempo corrido.

**Som** (`pipeline/som.js`, marcador `/*__SOM__*/`, no molde do `../cantography`): Web Audio
gerado na hora, sem arquivo. Cadeia de saída com corte de 30 Hz, compressor, limitador e teto
suave; sala de 3 s de ruído; pad de duas serras desafinadas por cena (acordes em ré, tabela
`CENAS` por `id` do roteiro); sinos FM; texturas por cena (água, 60 Hz da linha, vento, vento
picotado no corte, seca). **Quanto mais perto, mais ruído elétrico**: `Som.perto(p)` recebe do
mapa zoom × linhas de alta tensão a até 160 px do centro (pesadas pela tensão) e sobe volume,
brilho e faíscas do zumbido de 60 Hz. O ♪ (ou M) liga e desliga, guardado em `electra-som`;
tour aberto por link toca mudo até o primeiro gesto (aviso "♪ Tap to turn the sound on").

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
(`python3 -m http.server <porta> --bind 127.0.0.1` na raiz ou em `dist/`, e
`terminal-browser open 127.0.0.1:<porta> --split right`; as portas 8765 e 8931 já têm outros servidores); a ficha abre por endereço:
`#usina/<CodCEG>`, `#usina/~<índice>` (agregado), `#lt/<i>`, `#se/<i>`, `#gd/<i>`; `?sistema=1` abre o
painel de operação.
