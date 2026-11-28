# CLAUDE.md

## What it is

`index.html` — a map of Brazil’s power system (plants, transmission, substations, planned
projects, distributed generation), sibling of `../rios-do-brasil`. MapLibre GL 4.7.1 is vendored in
`pipeline/vendor/`; the data lives in `dados/<name>.<hash8>.json.gz` (zopfli, with the content hash
in the name for long caching) and the page loads it with `fetch`. **It runs only over HTTP**
(GitHub Pages; decided on 2026-11-27, `file://` is no longer a requirement). Nothing is requested
from another domain: the style has no `glyphs`, `sprite` or tiles.

## How it is built

`pipeline/baixa_*.py` read the beelink lake (`lake.py`: SQL over stdin to the remote DuckDB,
`-readonly`, with `LOAD spatial` and `geometry_always_xy = true` already set) and write
intermediate JSON (gitignored). `monta_pagina.py` replaces the `/*__X__*/` markers in
`pipeline/template.html`, writes `../index.html` and rebuilds `../dados/` (deletes it and writes it
again, with the list of files in `<script id="dados">` and a generated `dados/README.md`). **Edit the template, never `index.html`.**
Each script prints its check counts; compare them with `tasks/done/platform-v1.md` (section "v1"),
which has the measured numbers.

Code identifiers and comments are in Portuguese; docs and commit messages are in English
(`type: lowercase description`).

## Build, language and mobile

- `bun run build` (`scripts/build.js`, modelled on `../cantography`) minifies `index.html` into
  `dist/`, checks that every file in the data manifest exists, copies `dados/`, minifies `sw.js` with the cache named after the commit and copies the icons, manifest
  and `og.jpg`. The Pages workflow publishes `dist/`. The root `index.html` and `dados/` are the
  versioned product.
- The `.gz` files are zopfli (falling back to gzip -9 without the module). Pages serves them as
  `application/gzip` without `Content-Encoding`: the page opens them with `DecompressionStream` and
  reads them directly if the first byte is not `0x1f`. The service worker keeps `dados/` in a
  separate cache (`electra-dados`) that survives deploys.
- The mono font is also a file (`dados/mono.<hash>.woff2`, preloaded). Plants, grid and outline
  load with `fetchpriority=high`; the rest with `priority: 'low'`, and with `saveData` or a 2g/3g
  network nothing is prefetched while idle. The map renders at most at 2× (`pixelRatio`), even on
  a 3× screen.
- New data (2026-11-27): `baixa_sin.py` also reads CCEE (PLD, the daily swing of the hourly PLD,
  free market), PTAX (US$ in English, month by month) and SEEG (yearly emissions);
  `baixa_ccee.py` writes `ccee_usinas.json` (physical guarantee, CVU, live auctions, CCC, estimated
  emissions) for the plant card. Prices in US$ only in English; in Portuguese, R$.
- 2026-11-28: `baixa_sin.py` adds the free-market daily curve (`perfil`: CCEE
  `consumo_horario_perfil_agente`, free + special consumers, and the hourly PLD, per submarket and
  hour of day, aggregated on the beelink; that table names every load and its CNPJ, so nothing per
  load leaves the lake) for panel chart `g10`. `baixa_distribuidoras.py` writes
  `distribuidoras.json` (`dDist`): for the municipality’s dominant utility (by distributed
  generation, an approximation until BDGD brings the concession areas), the tariff in force
  (A4 Green and B3 White by time of use, B3 conventional, TUSD + TE in R$/MWh; the last one with
  `ate` when a review expired before the next was published) and DEC/FEC of the last full year,
  matched by CNPJ because names change with mergers. US$ in English everywhere: monthly series at
  each month’s PTAX, current values at the 12-month average.
- Only plants, grid, outline and MapLibre load before the first frame (with
  `<link rel=preload>`); per-plant series, distributed generation and SIN load on demand
  (`precisaGer/precisaGd/precisaSin`) or while idle once the map is ready.
- **All interface text lives in `pipeline/i18n.js`** (PT and EN; a key missing in EN falls back to
  PT). Static markup uses `data-t` (text), `data-tp` (placeholder) and `data-ta` (aria-label); JS
  uses `t('key', …)`. Numbers and dates follow `LOC` (`pt-BR`/`en-US`). Default: English;
  `?lang=pt` or the stored choice (`electra-lingua`) switch it. New text without both languages is
  a bug. Names from the source (plant, municipality, owner) are not translated; SIGA fuels are
  (`COMB_EN`). Inside single-quoted JS strings use the typographic ’, never a straight apostrophe.
- System panel colours: its own muted tokens `--s-hid/--s-ter/--s-eol/--s-sol` ("ardósia e areia", 2026-11-28, validated for colour blindness on the light and dark surfaces). The map keeps the brighter `--f-*` source colours: the muted thermal would read as the map's oil.
- Mobile (≤ 720 px): the side panel, the card and the system panel become bottom sheets with safe
  area, `dvh`/`--vvh` and 16 px inputs; touch targets of 14 px and no hover hints.
- `og.jpg` comes from Playwright’s bundled chromium at 1200 × 630 (never the installed Chrome).

## Tour

`?tour=` (or `?tour`, `?tour=1`; default language), `?tour=en` or `?tour=pt` (choose the
language), or the ▶ Tour button. The script is in `design/tour.json` (EN and PT per scene),
injected by `monta_pagina.py` at the `/*__ROTEIRO__*/` marker; the engine is `pipeline/tour.js`
(marker `/*__TOUR__*/`, inside the IIFE). **Numbers and sentences were checked two ways in
`design/tour.md`: only the cameras may be tuned**, by looking at screenshots (`window.tourCena(i)`
holds scene i still; `window.tourCamera()` reads the camera). The duration comes from the sentence
(1.5 s + 65 ms per character, between 7 and 16 s): today 111 s in PT and 110 s in EN (11 scenes),
with a 2-minute cap. Prices in EN are in US$ (PTAX). A scene’s `painel.foco` scrolls the system
panel to that chart (`figure[data-g=…]`). During the tour the pitch goes to 60°, circles lie flat
on the ground (`circle-pitch-alignment: map`) and grow; Esc restores layers, sources, panel and
camera. `?rapido=N` speeds up the clock. A single bar covers the whole tour (`inicioDe`/`total`),
with marks at scene changes and the elapsed time.

**Sound** (`pipeline/som.js`, marker `/*__SOM__*/`, modelled on `../cantography`): Web Audio
generated on the fly, no files. Output chain with a 30 Hz cut, compressor, limiter and soft
ceiling; a 3 s noise room; a pad of two detuned saws per scene (D chords, the `CENAS` table by the
script’s `id`); FM bells; per-scene textures (water, the line’s 60 Hz, wind, chopped wind during
curtailment, drought). **The closer, the more electrical noise**: `Som.perto(p)` receives from the
map zoom × high-voltage lines within 160 px of the centre (weighted by voltage) and raises the
volume, brightness and sparks of the 60 Hz hum. ♪ (or M) toggles it, stored in `electra-som`; a
tour opened from a link plays muted until the first gesture ("♪ Tap to turn the sound on").
Outside the tour (map sound on): `Som.ambiente(mix)` gets, from `medeProximidade` in `tour.js`, the
capacity of each source among the plants within 160 px of the centre (water, wind, thermal, solar)
and fades one layer per source (water noise, wind, a low thermal rumble, a fine solar shimmer with
high bells); the 60 Hz hum now needs high-voltage lines nearby (saturates at ~12 lines of 500 kV)
and drops to 6% of the zoom level without them. `Som.toque(tipo)` plays a short click per element
type when one is picked on the map or in the search (`somDe` in the template): drop for hydro,
whoosh for wind, bells for solar, thud for thermal, a clean beat for nuclear, a spark for lines,
a 120 Hz blip for substations and a soft bell for municipalities.

## Pitfalls

- **Privacy**: nothing per person leaves the lake. Distributed generation is aggregated per
  municipality on the beelink (no CPF/CNPJ, holder or postcode). In SIGA, records ≤ 10 kW from a
  distributor under the "(REG)" regime are solar systems on homes, with the resident’s name and the
  home’s coordinates: `baixa_usinas.py` sums them per municipality (`ap=2`, `q` = count). Do not
  undo this.
- **CEG**: compare only letters and digits, the first 14 (SIGA `.1`, ONS `.01`, SIGEL without
  dots).
- **ONS series**: "sets of plants" come with `ceg='-'` and do not match a plant; Itaipu is measured
  whole (14 GW) while ANEEL has only the Brazilian share (7 GW) — the card does not compute a
  capacity factor when the series exceeds the ANEEL capacity by 10%.
- **Lines**: ONS abbreviates substation names ("S.JOAO PIAUI II"); matching with the EPE route
  tries the name and then the endpoints (≤ 10 km from the from/to substations, same voltage).
- **Start view**: `maxBounds` must leave room in latitude: with −48..18 a tall phone screen could
  not zoom out enough and cut off Acre (fixed 2026-11-28, now −60..30). The start box is the
  mainland (`BRASIL`), not the ocean to the east.
- **Circle size**: below zoom 3.8 (all of Brazil on a desktop) the radius halves per zoom level
  with the map (`PASSOS`), so a phone shows the desktop picture scaled down instead of Belo Monte
  and Tucuruí covering Pará.
- **SIN series** (`baixa_sin.py`): `trim(id_subsistema)`; the 'SIN' row of the balance is already
  the total; wind/solar curtailment is half-hourly (MWh = sum ÷ 2). The script prints the 2025
  check against the gotcha.
- **CCEE**: hourly PLD is hourly only since 2021 (before, weekly by load level with rows repeated
  3×); `MES_REFERENCIA` is an integer YYYYMM. Live auctions only (revenue > R$ 100k in the window).
- Lake gotchas: `../rodado/docs/context/gotchas/br_{aneel_dadosabertos,ons_dados_abertos,epe_webmap,aneel_sigel,ccee_dadosabertos}.yml`.

## Verification

`bun run test` (or `python3 -m pytest tests -q`) runs the suite; the deploy workflow runs it before
building, so a failing test keeps the page off the air (`.github/workflows/testes.yml` covers pull
requests and pushes that only touch `pipeline/*.py`). The tests read only the versioned product
(`index.html`, `dados/`, `design/tour.json`, `pipeline/*.js`), never the gitignored pipeline JSON:

- `tests/test_dados.py`: manifest complete, every hash in a file name matches its content, no
  orphan in `dados/`, preloads point to the manifest, no leftover `/*__X__*/` marker, plant columns
  aligned, total capacity plausible, home-system aggregates (`ap=2`) with a generic name and an
  owner that is a company (the rule lives in `pipeline/privacidade.py`, shared with
  `baixa_usinas.py`).
- `tests/test_textos.py`: every PT key has EN, every `t('…')`/`data-t*` key exists, the tour has
  both languages, unique ids, a sound entry per scene, valid `painel.foco`, no R$ in English and
  fits 2 minutes (same formula as `durDe`).
- `tests/test_navegador.py`: Playwright’s bundled chromium (never the installed Chrome; skipped
  when it is missing, `python3 -m playwright install chromium-headless-shell`): loads with no JS
  error on desktop and two phone sizes, Brazil fits the phone centred and fills ≥ 85% of the width,
  and the largest circle’s radius stays ≤ 4% of the screen width.

Re-run `monta_pagina.py` after changing the template, `i18n.js`, `tour.js`, `som.js` or
`tour.json`: the tests check `index.html`, not the sources.

Visual check through the `terminal-browser` skill (`python3 -m http.server <port> --bind
127.0.0.1` at the root or in `dist/`, then `terminal-browser open 127.0.0.1:<port> --split right`;
ports 8765 and 8931 already have other servers). A card opens by address: `#usina/<CodCEG>`,
`#usina/~<index>` (aggregate), `#lt/<i>`, `#se/<i>`, `#gd/<i>`; `?sistema=1` opens the operation
panel.
