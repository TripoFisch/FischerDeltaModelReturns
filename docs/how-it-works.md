# How it works

For the default/research split, actual particle equations and unresolved interfaces,
read [current model status](current-model.md), reconciled on 8 December 2026.
Diagrams describe responsibilities and data paths; they do not certify forecast skill.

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
   ocean, waves and land, and flood stages. Every one is in
   [references.md](references.md).
2. **Gather.** One adapter per service (`python/fdmr_adapters`) turns what it
   reads into SI units and names its source. Every value lands in the local
   store with its time and source.
3. **Model runner.** Each kind of water runs as its own block, set up by its
   region package and computed by the math library:
   - the rivers from their dams, with virtual gauges where ungauged
     catchments bring storm water in (#116, #151);
   - the Delta on DWR's DSM2;
   - the export canals;
   - the Bay from NOAA's SFBOFS, with its surface and near-bed currents
     beside the depth mean (#111), and NOAA's wind and the waves for what
     floats (#114);
   - the coast past it, from NOAA's West Coast model (WCOFS), joined to the
     Bay mesh to mesh, past the Farallones to the shelf break (#113);
   - the Rhine-Meuse's and the Columbia River's tidal branches, networks
     built from open data and run on our own solver (#23, #152, #194);
   - the flood stages.

   In the Delta our own Saint-Venant solver runs beside DSM2's HYDRO, as a
   shadow and a selectable model version. DSM2 remains the default. DWR's inputs
   reach our solver through our driver; the alternative publishes its own water,
   EC transport and represented flooded cells. Its transport is warmed on HYDRO
   before transfer to the expanded solver grid. Publishing the alternative is not
   evidence of superiority: inspect current matched results, not a historical
   single-station gate. Publish joins the reaches and writes the cycle.
4. **Published.** One folder per cycle, with `current` pointing at the
   newest. Every prediction is also kept in the prediction ledger and scored
   when its measurement arrives. Nightly, the model is rerun as of five days
   before and scored against persistence, and each day's forecast of each
   later day is written out for the validation page (#103, #146). A what-if
   the owner sends is published as its own file set beside the cycles (#130).
5. **Seen.** The model runner's Caddy serves the viewer and the files, and
   the web edge routes to it. In the browser, a web worker moves particles on
   the published flows, fetching each reach's days as the time shown needs
   them (#133), and the map only draws. The reading pages, and each region's
   validation page and model editor (#131), show every check. A person reads
   them, and any change is made by hand.

## 2. One cycle

What runs, in order, at each cycle. Each region's timers run `cycle.sh`
at its own times: hourly (the rivers, and a network built from open data
where a region has one: the Rhine-Meuse's and Columbia's tidal branches), `full` every six
hours where a region has reaches an external model drives (the Bay-Delta:
adds the Delta, its export canals, the Bay and the coast) and nightly (adds
channel measurements, river calibration, the exchange at the Golden Gate,
the sea off the Rhine-Meuse and the nightly regime). A cycle that is still
running when the next is due makes the next wait.

The steps are built from the region's reaches (`fdmr_runner.cycle`, #180):
each reach's driver by its kind and its flow source (`fdmr_runner.drivers`),
in the order the handoffs pass the water on. No step is named for a place or
a file.

```mermaid
flowchart TD
  t["systemd timers, each region at its own times<br/>hourly / full every 6 h / nightly<br/>the steps built from the region's reaches (fdmr_runner.cycle)"] --> fe
  fe["fetch<br/>fdmr_runner.fetch: every adapter the region uses;<br/>a failed fetch is named in fetch-status, the rest carry on"] --> n1{nightly?}
  n1 -- yes --> ca["calibrate rivers<br/>fdmr_runner.calibrate: wave travel times<br/>measured between gauges (section 4)"]
  n1 -- no --> nw{a network<br/>from open data?}
  ca --> nw
  nw -- yes --> nr["our solver on the store's readings:<br/>the Rhine-Meuse tidal branches, chloride carried<br/>fdmr_runner.network_run (#152)"] --> d1
  nw -- no --> d1{full cycle,<br/>with a DSM2 reach?}
  d1 -- yes --> h["DSM2 HYDRO: flows and levels<br/>fdmr_runner.delta on DWR's study, live inputs"]
  h --> q1["QUAL: salinity (EC)"] --> q3["QUAL: water temperature on live weather"] --> gt["GTM: suspended sediment<br/>fdmr_plugins.dsm2.sediment"]
  gt --> cn["export canals<br/>fdmr_runner.canals"] --> cg["verify coastal source grid and window<br/>fdmr_runner.coast --grid-only"] --> by["Bay: NOAA SFBOFS, net flow made the Delta's,<br/>carried past 48 h by tides, outflow and wind, quality corrected;<br/>depth layers, surface and bed views, wind and waves;<br/>HF radar check beside it<br/>fdmr_runner.bay"]
  by --> co["coast: NOAA WCOFS cut by OPeNDAP, joined to the Bay<br/>mesh to mesh 7.5 km inside its open boundary,<br/>carried past 72 h by tides and wind<br/>fdmr_runner.coast (#113)"]
  co --> sh["shadow: our solver beside HYDRO, 21 days<br/>gates and operating rules, own EC transport,<br/>compared in shadow.json; never stops the cycle<br/>fdmr_runner.shadow"]
  d1 -- no --> n3{nightly?}
  n3 -- yes --> xg["exchange at the Golden Gate: parcels on the Bay's<br/>published fields, return fraction, the flood's catchment,<br/>water age; the Bay's next publish carries it<br/>fdmr_runner.exchange (#110)"] --> pu
  n3 -- no --> pu
  sh --> pu["publish<br/>rivers routed with their heat budget and virtual gauges;<br/>every reach joined; flood stages and the land below the water<br/>(fdmr_runner.flood); overlays and charts; assumptions;<br/>the maths each reach ran; the sturgeon forecast<br/>(fdmr_plugins.biology), blooms"]
  pu --> le["ledger: this cycle's predictions kept"]
  le --> n2{nightly?}
  n2 -- yes --> ni["nightly regime<br/>fdmr_runner.nightly (section 3)"]
  n2 -- no --> done(["current points at the new cycle"])
  ni --> done
```

The chart follows the Bay-Delta. Each step runs only where the region has
the reach it drives: the coast where it has a coastal-field reach from NOAA's
models (and `coast.toml`), the exchange where it has `exchange.toml` and a Bay
already published.

The coastal grid preflight precedes the Bay ownership cut. Where the coastal
land mask cannot receive a proposed shared edge, the cut retains adjacent
triangles from the original Bay water mesh until the final coastal mesh is
connected and every edge has a receiver. It does not invent coastal currents
over land. Regional publication checks the actual serialized pair, including
model variants; a missing or incompatible seam leaves the previous regional
publication current.

**What-ifs** run outside the cycles (#130). The owner sends one from the
model editor to `fdmr_runner.whatif serve`. A timer runs the oldest waiting
one every five minutes, while no cycle is running, under the experiments'
lock and at low priority. It reruns the cycle's own steps on a copy of the
region's data with the change made, and publishes the result under
`whatif/<id>/`, which the map opens at `?whatif=<id>`.

### Rain and virtual gauges

NOAA Stage IV observations and PRISM normals are stored in millimetres for
daily buckets ending at 12:00 UTC. The fetcher averages finite, nonnegative
cells after applying the provider's missing-value flags. Where coverage is
partial, the stored qualifier `valid_cells=N/M` gives the number of valid
cells out of those selected. An area with no valid cells has no usable rain
value for that day. Site summaries count valid rain days and compare against
the normal only when every observed day has a valid normal for the same date.

Each cycle retries missing and invalid area-days within the 14-day soil and
40-day catchment windows, including dates before the latest valid reading.
A valid provider replacement updates the same store timestamp. For an older
repair, call `NwsPrecipAdapter.fetch(areas, start, end)` on a backed-up store
with the intended areas and inclusive UTC dates. Historical published cycles
remain snapshots of what they issued.

The gauge fetch includes the measured series named in `virtual_gauges.toml`
through the USGS, CDEC or Rijkswaterstaat observation adapters. The default
parameter is discharge. A series shared with a river gauge uses the same
fetch. The model uses observations available through the cycle cutoff and
uses the estimated flow in gaps or after the record. For the curve-number
estimate, forecast rain can fill hours without measured rain. Where both
sources lack an hour, the estimate uses zero forcing and reports the gap in
its assumptions, including gaps in the preceding ten days used to initialize
runoff.

## 3. Validation

How the model is checked, and how a change to it is made. Every published
prediction is kept, scored when the measurement arrives, and set against
persistence (the last reading, held) and, where a reach corrects a source
model (NOAA's Bay salinity and temperature, the rivers' temperature),
against that model as it came. Every check uses one set of standard
measures (`fdmr_plugins.measures`, #103). Nightly, the model is rerun as of five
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
  sc --> fd["each day's forecast of each later day, and each<br/>station hour by hour: validation/forecasts.json,<br/>series.json (#103, #146)"]
  fd --> vp["validation page, per region<br/>/sturgeon/&lt;region&gt;/validation/ (#131)"]
  sc --> pg["check pages<br/>check.html, nightly.html, assumptions.html"]
  cyc["each cycle's own checks<br/>DSM2 against stations (flow, EC, temperature, SSC);<br/>Bay against stations, bottom sensors and HF radar;<br/>X2 at the surface and the bed; the coast against buoys,<br/>radar and satellite sea level; the Rhine-Meuse network<br/>against its stations; our solver against HYDRO (shadow.json)"] --> pg
  rep["validation reports, by region<br/>docs/validation/*.md from tools/validation/checks.toml:<br/>standard measures, held out or not, beside published skill"] --> vp
  ex["experiments: past barriers and gate changes rerun<br/>fdmr_runner.experiment; known misfits documented"] --> vp
  em["the what-ifs' emulator, trained on the model's own runs<br/>fdmr_runner.emulator; each year held out in turn (#193)"] --> vp
  lg --> pe(["a person reads them"])
  pg --> pe
  vp --> pe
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
- **An edit in the model editor changes nothing live** (#131). It stays in
  the visitor's browser, or becomes a what-if file or a proposed patch to
  the region's data. A what-if the owner sends runs as its own file set and
  goes into no ledger (#130).

## 5. Where it runs

```mermaid
flowchart LR
  inet(["the internet"]) --> e["CT 703 web edge<br/>tripofisch.com routes"] -->|"/sturgeon/bay-delta/, /sturgeon/rhine-meuse/, /sturgeon/columbia/"| cad["Caddy :8091 on CT 705<br/>runner/web"]
  cad --> app["the viewer's build: map, validation page, editor<br/>(deploy_app.sh)"]
  cad --> pubd[("/srv/fdmr-data/publish")]
  cad -->|"/runner/, the owner's key only"| wi["what-if endpoint :8092<br/>fdmr_runner.whatif serve"]
  wi --> wq[("/srv/fdmr-data/whatif<br/>the queue")]
  tm["systemd timers on CT 705<br/>runner/schedule"] --> run["model runner<br/>~/fdmr, ~/venv"] --> pubd
  tm --> ww["what-if worker, every 5 minutes<br/>fdmr_runner.whatif work"]
  wq --> ww --> pubd
  run --> dsm[("/srv/fdmr-data/dsm2<br/>DSM2 built from source")]
```

Both containers are on the webserver host. The model runner touches no other
machine.
