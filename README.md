# Electra — Brazil’s power system, mapped

**[rodado.xyz/plataformas/electra](https://rodado.xyz/plataformas/electra/)** · English by default, Portuguese with
[`?lang=pt`](https://rodado.xyz/plataformas/electra/?lang=pt) or the PT/EN switch.

![Electra](design/readme.jpg)

An interactive map of Brazil’s electricity system: **where the power comes from, where it flows
and where it arrives**.

- **Map:** 6,792 power plants in operation (220.9 GW) by source and capacity; 2,243
  transmission-line routes (1,805 matched to the ONS register, which gives a route to 96% of its
  1,875 active lines); 907 substations; EPE’s planned projects; and rooftop solar in 5,561
  municipalities. Search by plant, substation or municipality; dark theme; a panoramic view that
  tilts and rotates the map (no terrain).
- **Plant card:** monthly generation verified by ONS since 2000 and the capacity factor, plus what
  the CCEE market operator and the SEEG inventory know about the plant (2,970 plants): physical
  guarantee, variable unit cost of thermal plants, live auction contracts and their revenue, the
  generation cost of isolated systems (CCC) and estimated emissions.
- **Municipality card:** distributed generation, plus the dominant utility’s tariff in force
  (peak, shoulder and off-peak for medium and low voltage) and its outage indices (DEC/FEC).
- **System operation panel:** month by month since 2000, per subsystem: load and generation by
  source, reservoirs, marginal cost, spot price (PLD) by submarket, the PLD swing within the same
  day (since 2021), a typical day of free-market consumption against the hourly spot price, the
  share of consumption bought on the free market, wind and solar curtailment,
  international exchange and yearly emissions from power generation. Prices are shown in US$ in
  English (converted month by month at the PTAX rate) and in R$ in Portuguese.
- **[2-minute tour](https://rodado.xyz/plataformas/electra/?tour=):** eleven cinematic scenes about
  variable supply, curtailment, price risk, hour-by-hour prices, behind-the-meter generation and
  commercial and industrial load, with generated music: the 60 Hz hum of the grid grows as the
  camera nears the high-voltage lines. Every figure is checked two ways against the data
  ([`design/tour.md`](design/tour.md)).

Open data from ANEEL, ONS, EPE, CCEE, SEEG, the Central Bank (PTAX) and IBGE. In English, money is
in US$: monthly series at each month’s PTAX rate, current values at the 12-month average.

**Privacy.** Of the 22,800 “plants” in ANEEL’s register, 16,033 are individual solar systems of up
to 10 kW on isolated homes, registered under the resident’s name. On the map they are summed by
municipality and source, without names. A plant of up to 100 kW owned by a private individual is
shown without its owner.

## Build

```bash
cd pipeline
python3 baixa_base.py && python3 baixa_usinas.py && python3 baixa_rede.py
python3 baixa_geracao.py && python3 baixa_gd.py && python3 baixa_sin.py   # ~1 min, aggregated on the beelink
python3 baixa_ccee.py                                # plant card data from CCEE and SEEG
python3 baixa_distribuidoras.py                      # tariff and DEC/FEC of each municipality's utility
python3 monta_pagina.py                              # writes ../index.html and ../dados/ (zopfli if available)
cd .. && bun install && bun run build                # dist/: minified HTML, CSS and JS, data, sw.js, icons, og.jpg
```

The HTML is 36 kB over the network (115 kB uncompressed). Data lives in `dados/<name>.<hash8>.json.gz`, cached
long-term because the content hash is in the name; the first frame needs about 0.72 MB and the rest
loads on demand ([`dados/README.md`](dados/README.md) lists the files). It runs only over HTTP (GitHub Pages, or `python3 -m http.server` at the repo root),
not from `file://`.

**Tests:** `bun run test` checks the data files and their hashes, both languages, the tour’s
length and the privacy rule, and opens the page in a headless browser on desktop and phone sizes.

**Deploy:** `.github/workflows/deploy.yml` runs the tests and `bun run build` on every push to `main` and
publishes `dist/` to GitHub Pages. The service worker caches the page under the commit name, so each
deploy is downloaded once, and keeps the data files in a separate cache that survives deploys.
All interface text lives in `pipeline/i18n.js` (PT and EN).

**Not on the map yet:** DEC/FEC per consumer set and the exact concession areas, Luz para Todos,
consumption per municipality and the distribution grid (BDGD). See
[`tasks/`](tasks/).
