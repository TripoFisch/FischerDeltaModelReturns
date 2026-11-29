# How it works

How the model gets its data, runs, publishes and checks itself: in block
diagrams first, then in words. Each box names the code that does it, so every
step can be followed to its source. The maths in each kind of water, with its
sources, is in [maths.md](maths.md); every number it is set with, in
[parameters.md](parameters.md); every source cited anywhere is in
[references.md](references.md); every assumption the model makes about data it
does not have is published with each cycle and listed on the site's
assumptions page.

## 1. Data flow

From the agencies' services to a visitor's screen. Nothing reaches the screen
that the model runner has not published, and the screen computes nothing
about the water: it moves particles on the flows it is given (specification
4.3, `seams.toml`).

![Sturgeon: how the data flows, from public data services through the model runner to a visitor's screen](data-flow.svg)

The picture is drawn by `tools/data_flow.py` (`--check` in CI keeps it
current). Read left to right:

1. **Public data services.** Gauges, forecasts, operations, satellites, the
   ocean and land, and flood stages. Every one is in
   [references.md](references.md).
2. **Gather.** One adapter per service (`python/fdmr_adapters`) turns what it
   reads into SI units and names its source. Every value lands in the local
   store with its time and source.
3. **Model runner.** Each kind of water runs as its own block, set up by its
   region package and computed by the math library:
   - the rivers from their dams;
   - the Delta on DWR's DSM2;
   - the export canals;
   - the Bay from NOAA's SFBOFS;
   - the flood stages.

   Our own Saint-Venant solver runs beside DSM2's HYDRO, as a shadow. It is
   compared every cycle and not published (#120); switching HYDRO off is
   2.0 (#126). Publish joins every reach at its hand-offs and writes the
   cycle.
4. **Published.** One folder per cycle, with `current` pointing at the
   newest. Every prediction is also kept in the prediction ledger and scored
   when its measurement arrives. Nightly, the model is rerun as of five days
   before and scored against persistence.
5. **Seen.** The model runner's Caddy serves the viewer and the files, and
   the web edge routes to it. In the browser, a web worker moves particles on
   the published flows and the map only draws. The reading pages show every
   check. A person reads them, and any change is made by hand.

## 2. One cycle

What runs, in order, at each cycle. Three timers run `cycle.sh`: hourly (the
rivers), every six hours (adds the Delta, its export canals and the Bay) and
nightly (adds channel measurements, river calibration and the nightly regime).
A cycle that is still running when the next is due makes the next wait.

```mermaid
flowchart TD
  t["systemd timers<br/>hourly / delta every 6 h / nightly 00:05 PST<br/>each region in turn: sf-bay-delta, test-colorado, rhine-meuse"] --> fe
  fe["fetch<br/>fdmr_runner.fetch: every adapter the region uses;<br/>a failed fetch is named in fetch-status, the rest carry on"] --> n1{nightly?}
  n1 -- yes --> ca["calibrate rivers<br/>fdmr_runner.calibrate: wave travel times<br/>measured between gauges (section 4)"]
  n1 -- no --> d1{delta cycle,<br/>with DSM2?}
  ca --> d1
  d1 -- yes --> h["DSM2 HYDRO: flows and levels<br/>fdmr_runner.delta on DWR's study, live inputs"]
  h --> q1["QUAL: salinity (EC)"] --> q3["QUAL: water temperature on live weather"] --> gt["GTM: suspended sediment<br/>fdmr_plugins.dsm2.sediment"]
  gt --> cn["export canals<br/>fdmr_runner.canals"] --> by["Bay: NOAA SFBOFS, net flow made the Delta's,<br/>carried past 48 h by tides plus outflow, quality corrected,<br/>three depth layers; HF radar check<br/>fdmr_runner.bay"]
  by --> sh["shadow: our solver beside HYDRO, 21 days<br/>gates and operating rules, tidefile, QUAL on it,<br/>compared in shadow.json; never stops the cycle<br/>fdmr_runner.shadow"]
  d1 -- no --> pu
  sh --> pu["publish<br/>rivers routed with their heat budget; every reach joined;<br/>flood stages and the land below the water (fdmr_runner.flood);<br/>overlays; assumptions; the maths each reach ran;<br/>the sturgeon forecast (fdmr_runner.fishing), blooms"]
  pu --> le["ledger: this cycle's predictions kept"]
  le --> n2{nightly?}
  n2 -- yes --> ni["nightly regime<br/>fdmr_runner.nightly (section 3)"]
  n2 -- no --> done(["current points at the new cycle"])
  ni --> done
```

## 3. Validation

How the model is checked, and how a change to it is made. Every published
prediction is kept, scored when the measurement arrives, and set against
persistence (the last reading, held). Nightly, the model is rerun as of five
days before, with only what was measured before then and the river forecasts
issued before then (where they were kept; other forecasts are held). One
honest limit: a measurement revised or filled in later is used as revised,
because the store keeps only each value's latest version. Nothing changes the model by
itself: a person reads the scores and logs, and any change is made by hand,
with its reason, in the code and its history.

```mermaid
flowchart TD
  cy["each cycle's predictions<br/>(live)"] --> led[("prediction ledger")]
  hc["nightly hindcast as of 5 days ago<br/>DSM2 --as-of, publish --as-of;<br/>forecasts that were in force then"] --> led
  me["measurements as they arrive<br/>(local store)"] --> sc
  led --> sc["score: measured less predicted, by lead time;<br/>RMS against persistence's RMS on the same pairs;<br/>skill = 1 - RMS / RMS persistence"]
  sc --> lg["nightly log<br/>publish/&lt;region&gt;/nightly/&lt;date&gt;.json"]
  sc --> pg["check pages<br/>check.html, nightly.html, assumptions.html, experiments.html"]
  cyc["each cycle's own checks<br/>DSM2 against stations (flow, EC, temperature, SSC);<br/>Bay against stations and HF radar; X2;<br/>our solver against HYDRO (shadow.json)"] --> pg
  ex["experiments: past barriers and gate changes rerun<br/>fdmr_runner.experiment; known misfits documented"] --> pg
  lg --> pe(["a person reads them"])
  pg --> pe
  pe --> ch["a change, by hand: named, sourced,<br/>in the code and its history"]
  ch -.-> cy
```

## 4. What changes by itself, and what does not

- **Nothing is tuned to the scores.** The ledger and the nightly hindcast
  measure; they never adjust.
- **One thing is refitted nightly from measurements:** each river segment's
  wave travel time and water factor (`fdmr_runner.calibrate`, specification
  9.1), from release changes and tracer signals measured arriving at the next
  gauge. Each night moves the stored value 30% of the way to the night's
  measured estimate (`calibration.blend`), and every night's values, with
  skill before and after, are appended to `calibration/<region>.log.jsonl`.
  It is measurement, not fitting to the score, and it is logged; it is listed
  here so that it is never mistaken for a silent modifier.
- **Every input past its last reading** is carried on in a named way (held,
  held at its 25-hour mean, its own forecast, a release rule) and each
  cycle's `index.json` says which, input by input (`reaches[].assumptions`).

## 5. Where it runs

```mermaid
flowchart LR
  inet(["the internet"]) --> e["CT 703 web edge<br/>tripofisch.com routes"] -->|"/sturgeon/bay-delta/, /sturgeon/rhine-meuse/"| cad["Caddy :8091 on CT 705<br/>runner/web"]
  cad --> app["the viewer's build<br/>(deploy_app.sh)"]
  cad --> pubd[("/srv/fdmr-data/publish")]
  tm["systemd timers on CT 705<br/>runner/schedule"] --> run["model runner<br/>~/fdmr, ~/venv"] --> pubd
  run --> dsm[("/srv/fdmr-data/dsm2<br/>DSM2 built from source")]
```

Both containers are on the webserver host. The model runner touches no other
machine.
