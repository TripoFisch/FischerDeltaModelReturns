# Run times

This page records historical runner measurements. The [maintenance review](quality/code-review-2.1.md) measures the filter, scheduler and viewer separately.

What takes the time on the runner (CT 705), measured on 27 November 2026, to choose what to speed up first. The ranking below is from before any change; the results of the first changes follow it. Each cycle now records, for every step before publish, its time and peak memory (`cycle_steps` in each cycle's index.json, written by `fdmr_runner.stepstat`). Wall-clock times come from the cycles' systemd journal; an experiment's phases come from its own record (`runs[].phases` in `data/sf-bay-delta/experiments/<name>.json`).

**The steps a cycle records now** (`fdmr_runner.cycle` since #180, `runner/schedule/cycle.sh` before; 30 Nov 2026), in order:
- **hourly:** `fetch`, and `network` where a region has a network built from open data (the Rhine-Meuse's, #152);
- **delta:** `fetch`, `network`, `dsm2` (HYDRO, then QUAL's salinity and temperature and GTM's sediment side by side), `canals`, `bay`, `coast` (NOAA's West Coast model joined to the Bay, #113), `shadow` (our own solver beside HYDRO, #120);
- **nightly:** `fetch`, `calibrate`, `network` and `exchange` (parcels at the Golden Gate, #110).

Each runs only for a region set up for it.

Publish follows them, and in the nightly cycle the nightly regime (the hindcast, the ledger's scores and the log); neither is in `cycle_steps`.

## Ranked by time spent per day

| Rank | What | One run | Runs per day | Per day | Kind |
|---|---|---|---|---|---|
| 1 | Bay-Delta fetch in the hourly cycle: about 250 requests, one after another, 1–2 s each | 6.5–7 min | 24 | about 160 min | waiting on the network |
| 2 | Publish in the hourly cycle | about 2 min | 24 | about 48 min | compute |
| 3 | Rhine-Meuse hourly cycle, whole | about 70 s | 24 | about 28 min | mostly fetch |
| 4 | Delta cycle's DSM2 runs: HYDRO 112 s, QUAL 89 s (EC 34, water sources 23, a run since removed, temperature 32), GTM sediment 197 s | about 6.6 min | 4 | about 27 min | compute |
| 5 | Fetch in the Delta cycle | about 6 min | 4 | about 24 min | waiting on the network |
| 6 | Bay (NOAA) step in the Delta cycle, including a 30 s gather | about 3 min | 4 | about 12 min | compute and fetch |
| 7 | Publish in the Delta cycle and the nightly cycle | about 2 min each | 5 | about 10 min | compute |
| 8 | Nightly fetch: 303 requests, one after another | 7.75 min | 1 | 7.75 min | waiting on the network |
| 9 | Nightly Delta hindcast | 416 s | 1 | about 7 min | compute |

**Whole cycles:**
- **Delta cycle:** about 19.5 min of wall-clock time for 563 s of CPU, with a memory peak of 6.0 GB of the container's 8 GB.
- **Nightly cycle:** about 19 min of wall-clock time for 578 s of CPU, with a memory peak of 3.9 GB.

## After the first changes (27 Nov 2026, 23:20 UTC hourly cycle)

The same hourly cycle, measured the same way, before (22:20) and after (23:20):

| | Before | After | Change |
|---|---|---|---|
| Whole hourly cycle, three regions | 10 min 16 s | 4 min 33 s | #34, #35 |
| CPU | 133 s | 42 s | |
| Memory peak | 2.64 GB | 1.66 GB | |
| Bay-Delta fetch | about 6.6 min | 153 s (257 fetches, no failures) | #34: hosts side by side, the pause per host; USGS's series lists kept a day |
| Bay-Delta publish | about 2 min | 31 s | #35 |
| Rhine-Meuse fetch | about 70 s | 68 s | one host (Rijkswaterstaat), so unchanged |

**Fetch (#34).** Each request is planned onto its host's queue, and the queues run side by side. USGS is now the longest queue, with 76 requests and a 1 s pause between them. The pause between requests to the same host is unchanged, so no host is asked faster than before.

**Publish (#35).** Profiled whole, under cProfile, a Bay-Delta publish took 169 s. Of that, 117 s was in the map's overlays.
- **The satellite temperature comparison, 61 s.** Each pixel was projected to UTM and its window checked in Python, 671,000 times.
- **The water-extent summary, 22 s,** rebuilt every hour from tiles that change every few days.
- **The level checks, 15 s,** which read a reach's record once per station.
- **The landmarks' nearest elements, 11 s.**
- **The 15 river reaches, 48 s.** Their dispersion and lateral mixing were worked out one step at a time.

Each was changed to give the same output: old and new wrote the same files byte for byte, on the live cycle at a fixed time.
- **The overlays** went from 95 s to 34 s, and to 12 s while the water-extent tiles are unchanged.
- **A whole publish** went from 35 s to 29.5 s, without the profiler.

## Memory (#36)

The Delta cycle's "6.0 GB peak" is systemd's MemoryPeak, which counts the page cache: the files read (NOAA's forecast files, DSM2's tidefiles), kept in memory the kernel gives back as soon as anything needs it.

**One Delta cycle, 28 Nov 2026.**
- **The cycle's memory, read during the run.**

| | |
|---|---|
| The page cache (`file`) | 3.3 GB |
| The programs' own memory (`anon`) | 33 MB |
| MemoryPeak, cache included | 5.0 GB |

- **Each step's largest process** (`cycle_steps`, peak_mb).

| Step | Largest process |
|---|---|
| fetch | 114 MB |
| DSM2 (`fdmr_runner.delta` with HYDRO, QUAL and GTM) | 749 MB |
| canals | 147 MB |
| Bay | 1,208 MB |

So the container's 8 GB is not at risk. Even running the DSM2 programs side by side (#37) needs roughly their sum, about 3 GB, not three times 6 GB. DSM2's temporary files are now on disk too, not in /tmp, which is memory here.

## Issues

Each optimisation has its own issue:

| Issue | What it covers |
|---|---|
| #34 | Fetch: pause per host, and fetch hosts side by side |
| #35 | Publish: profile it, and skip reaches that have not changed |
| #36 | Memory: the Delta cycle's 6.0 GB peak |
| #37 | DSM2: run the QUAL and GTM runs side by side |
| #38 | GTM sediment |
| #39 | The experiments' hold on the cycle lock |
| #40 | The Bay step and the nightly hindcast |

## GTM sediment (#38, 28 Nov 2026)

GTM's sediment run in each Delta cycle runs 133 days (1 August to 12 December for the 28 Nov 12:22 cycle): the four months the run starts back for QUAL's salt, plus the forecast. Each change was timed on a copy of that cycle's run folder, one setting at a time, holding the cycle lock so nothing else ran beside it:

| Run | Time | What it changes |
|---|---|---|
| As in the cycle | 203 s | |
| HDF5 output daily, not every 15 minutes | 197 s | Output only (and the map needs 15-minute steps) |
| 15-minute time step | Refused | GTM's step may not be longer than HYDRO's tidefile interval (5 minutes) |
| 2,000 ft cells, not 1,000 | 127 s | The maths: SSC 5.7% different on average |
| No longitudinal dispersion | 178 s | The maths: SSC 25% different |
| The last 45 days only | 71 s | The maths: SSC 5.6% different, the bed about a quarter as full (it starts bare) |

The 1,000 ft cells and the 5-minute step are DWR's own settings (its historical study's `gtm.inp`). The time goes with the number of cells, so it is spent computing, not writing output.

**Where it goes.** GTM's call stack was sampled every 2 s through one run (93 samples, `gdb`):

| Share | Where |
|---|---|
| 54% | Interpolating HYDRO's flow and area onto GTM's cells (`interp_network_linear`). Within it, 48% is the cross-section lookup `CxInfo` |
| 25% | Advection |
| 14% | The sediment's sources: erosion and deposition, 9% of it in `pow` for the shear velocity |
| 7% | Allocating temporary arrays each step |
| 6% | Dispersion |

**What changed.** `CxInfo` finds the band of a cross-section's elevation table that holds the water level. Its loop then carried on over every remaining level after the match. `runner/dsm2/gtm-speed.patch` stops it at the first match, the only one it uses. The patch gives the same numbers: every output dataset in `gtm_sed.h5` and the 437 MB bed file came out identical. CPU time fell from 197 s to 170 s (14%). The rest of the lookup's time is the lookups themselves: one per cell, and per quadrature point, at every time point.

**Not adopted.** The 2,000 ft cells and the 45-day run are faster but change the maths, so they would need validating against every SSC check (the issue's rule). Against the cycle's five SSC checks:
- the 45-day run is a little worse at all five;
- the 2,000 ft cells are mixed (better at Mallard Island and Old River, worse at Rio Vista and Holland Cut).

Neither is taken.

## The Bay step and the nightly hindcast (#40, 29 Nov 2026)

**The Bay (NOAA) step.** It was profiled whole under cProfile, into a scratch folder with no cache:

| Part | Time | What it is |
|---|---|---|
| Gather | 250 s | NOAA's SFBOFS hours, four downloads side by side. A first run fetches them all; the cycle's own folder keeps the hours it already has, so in a cycle this is the 30 s recorded above |
| Currents check | 144 s | Almost all of it is the download of up to 16 days of HF-radar currents from ERDDAP, the whole window again every cycle |
| Prepare, join, outflow, seams, quality, publish | about 15 s | Computing and writing |

- **The waste.** The radar hours were fetched afresh four times a day, though only the latest few were new.
- **The fix.** `hfradar.fetch_cached` keeps them in the Bay folder (`hfradar.npz`). It asks only for the hours since the newest held, plus the last 6 again, since late radar data fill in.
- **Measured afterwards (29 Nov, 12:41 UTC).** On a copy of the live cache (338 hours held, the newest 5.7 h old), the cached fetch asked for 11 hours rather than 338, and still took 138 s. The time is the server's: CoastWatch's ERDDAP takes about two minutes to answer a query on this dataset, however few hours it asks for. The cache saves the download but not the wait.
- **Off the critical path (#129, 29 Nov 2026).** The radar fetch now starts in a thread as soon as the Bay's hours are gathered, and the currents check waits for it only after the overlap, extension and corrections. Each cycle logs the wait that is left. In the 00:20 UTC Delta cycle on 30 Nov 2026 it read "radar waited on for 0 s after the corrections". When CoastWatch is reloading its datasets (a 404), the check records the failure and the cycle carries on.
- **The first layered cycle (#122, 29 Nov 12:27 UTC).** The Bay step took 6 min 14 s, against about 3 min before. It re-fetched NOAA's hours once, for the layers.

**The nightly hindcast.** The Delta hindcast took 337 s on 28 Nov. After HYDRO, its four runs side by side took:

| Run | Time |
|---|---|
| GTM sediment | 171 s |
| QUAL temperature | 37 s |
| QUAL salinity | 34 s |
| QUAL water sources | 25 s |

- **What the ledger used.** It scored the hindcast's flow, salinity and temperature, but not its sediment, though the map shows sediment and the Delta cycle checks it against turbidity gauges.
- **The fix.** The ledger now scores sediment too, live and hindcast. Each sediment check's turbidity gauge is turned into SSC through its area's published relation (dsm2.toml `[[sediment_checks]]`), so the hindcast's GTM run is used rather than dropped.
- **The water-source run.** It was removed from the model on 29 Nov 2026, live and hindcast. No gauge measures where water came from, so nothing could score it.
- **The days.** It keeps its 120-day start, which salinity needs (above).

## What this says

- **Fetching is the largest cost.** Its requests run one after another, and in the hourly cycle that is about 160 minutes a day of waiting. Running requests side by side, within each source's published rate limits, is the largest single saving, and it changes no maths.
- **Publishing costs about an hour a day.** It runs in every cycle, so it is the second target.
- **GTM sediment, at 197 s, is the slowest single computation.** It takes longer than HYDRO in the Delta cycle. Section "GTM sediment" above has where its time goes; a patch that changes no result took it to 170 s.
- **Memory.** The Delta cycle's 6.0 GB peak counted the page cache, which the kernel gives back as needed. The programs' own memory is far smaller (section "Memory (#36)"), so DSM2's QUAL and GTM runs now go side by side (#37). `/tmp` is in RAM, so trial runs go in `/srv/fdmr-data/scratch`.
- **The shadow (#120, 29 Nov 2026).** Our own solver beside HYDRO over the run's last days, then QUAL on its flows, adds a step to each Delta cycle, after the DSM2 programs have finished (tools/validation/solver/README.md). Over 14 days, tested once: 73 s (rules 8 s, solver 27 s, tidefile 2 s, QUAL 35 s, comparison 2 s), its process at most 838 MB. Over 21 days, as it runs now (dsm2.toml `[shadow] days`), in the 29 Nov 12:20 UTC Delta cycle: 98 s, at most 1.14 GB.

## Experiments

Each scenario is one HYDRO and one QUAL run over the experiment's period:

| Experiment | Period | HYDRO | QUAL | Build, gate override, read output | Waiting for the cycle lock |
|---|---|---|---|---|---|
| West False River barrier, 2015 | 18 months | 425–431 s | 139–140 s | under 5 s | 0 and 607 s |
| Suisun Marsh gates, 2023 | 12 months | 318–322 s | 92 s | under 3 s | 1,207 and 0 s |

- **HYDRO takes about 0.8–0.9 s per simulated day** and QUAL about 0.25 s per day.
- **The lock wait explains the earlier mystery.** Writing the gate override takes under a second. The 10–20 extra minutes seen in some runs were spent waiting for the cycle lock, while a Delta cycle ran.
- **The cost of holding the lock.** An experiment holds the lock for 7–10 minutes per scenario, so an hourly cycle that falls due waits behind it.

## The seabed's tiles (#107, 29 Nov 2026)

`tools/seabed.py` builds the seabed off-cycle; it is not part of any cycle. The build below ran on a 12-thread Windows desktop, not on the runner, from `regions/sf-bay-delta/seabed.toml`.

**Sources fetched: 4.4 GB.**

| Source | Size |
|---|---|
| CSMP | 550 MB of zips, 2.3 GB with the rasters taken out |
| BlueTopo | 245 tiles, 2.1 GB |
| NCEI Central California | 195 MB |
| DWR's Delta DEM | 70 MB |
| OFR 2014-1234 | 25 MB |

Fetched six at a time, this took about 15 minutes. Most of it was BlueTopo, where each tile waits about 10 s on S3 before it starts.

**Built: 89.9 MB in 9 minutes.**

| File | Size | Time |
|---|---|---|
| `sf-bay-delta.seabed.pmtiles` | 88.2 MB | 426 s |
| `sf-bay-delta.isobaths.pmtiles` | 1.17 MB | 104 s |
| `sf-bay-delta.seabed.json` | 0.49 MB | |

`sf-bay-delta.seabed.json` holds the six sources' outlines and the model's bed. It covers 533 triangles, of 8,242 checked, whose bed differs from the survey by more than 2 m.

The elevation tiles by zoom (Terrarium PNG, water only, elevations to 0.1 m):

| Zoom | Pixel here | Where | Tiles with water | MB |
|---|---|---|---|---|
| 16 | 1.9 m | the Gate and the Bar | 1,237 of 1,540 | 12.9 |
| 15 | 3.8 m | the same | 352 | 4.9 |
| 14 | 7.5 m | the Bay, the Delta, the coast to 3 nmi | 4,386 of 6,952 | 35.4 |
| 13 | 15 m | | 1,332 | 13.2 |
| 12 | 30 m | the Gulf of the Farallones and the shelf break | 569 | 15.0 |
| 6-11 | 60 m-1.9 km | everything | 218 | 6.8 |

- **Smaller than planned.** The 27 Nov plan reckoned on a few hundred MB; the build came to 90 MB. Only tiles with water are kept, and land is a flat 0, which compresses to almost nothing. Rounding to 0.1 m halves the PNGs.
- **Zoom 14 is two-fifths of the file.** Most of it is the Bay's open water.
- **Deeper than a zone's own zoom,** the viewer cuts its tiles from the deepest tile there is. For example, zoom 16 off the Farallones is drawn from zoom 12. No tiles are stored for those zooms.
- **Rebuilding.** The tool keeps its downloads and its tiles in its cache, so a second run redoes only what is missing. `--only model_bed` reads only the built tiles and the mesh: it sets a new mesh against the survey without the sources.

## The Rhine-Meuse tidal network, every hour (#152, 29 Nov 2026)

`fdmr_runner.network_run` runs our own solver on the tidal network built from open data (`regions/rhine-meuse/tidal.toml`) in every hourly cycle, before publishing, and publishes it as the reach `tidal`. Measured in the development container on a store fetched as the runner fetches it (22 days):

| Step | Wall | Peak memory | What |
|---|---|---|---|
| network | 5.4 s | 50 MB | 21 days of 5-minute steps (a week settling, 14 days published, to the end of the 48-hour sea level forecast), 20 channels, chloride carried, 15 days of field files |
| publish (the region) | 5.1 s | 134 MB | all seven reaches, the tidal network linked in |

Its fetch adds ten Rijkswaterstaat stations (five levels, five chloride) to the region's hourly fetch: about ten more requests an hour, each from where the store's record ends.

On the runner, in the first live hourly cycle (29 Nov 2026, 23:20 UTC), the solver took 5.9 s.

## The Columbia, an hourly cycle by hand (#194, 1 Dec 2026)

The Columbia's hourly cycle, run by hand in the development box (WSL) on a store of its own, each step through `fdmr_runner.stepstat` (`docs/regions/columbia.md`, "Its cost on CT 705"). Not yet on the runner; its timetable is written and not switched on.

| Step | Wall | Peak memory | What |
|---|---|---|---|
| fetch, the first | 218 s | 72 MB | 16 days of the region's gauges and stations, and 8 days of SSCOFS's nowcast station files (31 files of 4.2 MB, fetched whole on their own queue) |
| fetch, hourly | 40 s | 65 MB | the newest readings; SSCOFS's newest station file when one has landed, one every 6 hours |
| network | 3 s | 53 MB | 17 days at 300 s, 10 channels, no salt; the checks against NOAA's stations and SSCOFS |
| publish | 6 s | 90 MB | both reaches and the ledger, 3.6 MB |

## The coast past the Bay (#113, 29 Nov 2026)

`fdmr_runner.coast` runs in each Delta cycle after the Bay. NOAA's West Coast model (WCOFS) runs once a day, so most runs only rejoin the coast to the Bay's newest hours.

| What | Size or time |
|---|---|
| One output time, the region's box cut by OPeNDAP (3D current, temperature, salinity) | 1.22 MB, against 354 MB for the whole file |
| A day of output times | 39 MB |
| The 14 days, the first time | 117 MB |
| The step, measured locally against NOAA's live servers | 1.5 minutes, 0.27 GB peak |
| The published reach, before gzip | about 0.7 MB a day (19 MB for 28 days) |
| WCOFS's own levels kept, one output time (#149: u, v, w, temperature, salinity on its 40 s-levels, 16-bit) | 0.76 MB before compression (750,178 bytes of fields, 7,396 of level) |
| The same, a day (8 output times) | 6.1 MB before compression |
| The same, held (14 days and the forecast, 136 output times) | at most 104 MB |
| The same, fetched in their own nightly run (float32) | 1.5 MB an output time; 205 MB the first time, then 48 MB a night (8 past output times and the forecast's 24) |
| WCOFS's top level kept in each box (`u_top`, `v_top`, #150) | 14,792 bytes an output time, about 2.2 MB held |

**The archive.** The extension past 72 hours is fitted to a year of output times: 0.63 MB each, 1.8 GB for the year. It is fetched once by hand, newest first, outside the cycle (runner/README.md): about 40 output times a minute from CO-OPS's 30 days, 4.5 a minute from NCEI's archive. After that each run adds at most 64 output times. On the runner it holds 2,849 output times; 72 that NCEI does not have are kept in `missing.txt`, so they are not asked for every cycle.

**WCOFS's own levels (#149, 30 Nov 2026).** Each output time's 3D current, vertical velocity, temperature and salinity, as WCOFS wrote them on its faces and its 40 s-levels, are kept in the coast's work folder (`levels/`, the forecast's in its own folder) for the 14 published days, with `levels/grid.npz`, what places the levels in depth (`h`, the s-coordinates, `Vtransform`, `Vstretching`, `theta_s`, `theta_b`, `hc`). Each field is 16-bit over its own range at that output time, so its error is at most its range over 131,068 (0.0001 degC for 12 degC). The sizes above are before compression (the runner's log line "model levels: N fetched ..., M output times kept (X MB)" gives the measured total).

**The coast's budget (1 Dec 2026).** The levels were first fetched inside the Delta cycle, with every box from before the top level (`u_top`, `v_top`, #150) fetched again at once. The 12:20 UTC Delta cycle of 1 Dec 2026 ran past its 50 minutes: CO-OPS's server answered the levels' first request (an output file's description) with HTTP 504 after 8 minutes of asking, and the 14 days of boxes then took more than the 31 minutes left, so nothing was published. Now:

- **The levels have a run of their own** (`fdmr_runner.coast --levels`), after the nightly cycle's publish: the newest first, for at most `[model_levels] budget_min` (6) minutes a night, until all 136 are held. At 3.5 s a file, four at a time, the first 136 take about 2 minutes.
- **The cycle's fetching has a budget** (coast.toml `[budget]`): no request waits more than 120 s for the server or is asked again more than twice; no fetch starts after 12 minutes (the archive's share at most 3 of them) or after 28 minutes of the cycle's 50; the step is stopped at 35 minutes. What is left the next cycle fetches; this one publishes with what it holds, and the cycle's problems say how many were left.
- **A box from before the newer fields is used as it is.** The views and the top level are filled over the newest times that hold them (`fields.between`), so such a box is fetched again only after every missing output time, and only within the budget. A forecast cycle (32 output times) takes about 30 s, so a well server brings them all in over a few cycles.

## The exchange at the Golden Gate (#110, 30 Nov 2026)

`fdmr_runner.exchange` runs nightly on the Bay's published fields: 1,000 parcels per ebb for the return fraction, 500 per flood for the flood's catchment, and 500 per bay for the water age. Its first run, by hand on 30 Nov 2026, took 85 s for 24 ebbs, 14 floods and 4 bays.

**Joined to the coast, with the time scales (#161, #197; 30 Nov 2026).** The runs forward in time now hold the Bay and the coast together, and the return fraction is also run on the Bay alone with the same seeds. On the cycle published on 1 Dec 2026 06:00 UTC (downloaded from the website), on a desktop PC (WSL, one core): 230 s for the return fraction of 24 ebbs both ways; 33 s for the time scales (521 points 1.5 km apart, 4,216 parcels at each of two tides, 5.5 and 11.2 days of run); 10 s for the catchment, 8 s for the age on the published days alone; 285 s in all, peak memory 0.30 GB. `exchange.json` grew from 39 kB (the one published on 30 Nov 2026) to 98 kB, 55 kB of it the time scales.

**The Delta's time scales (#197; 1 Dec 2026).** `fdmr_runner.network_timescales` runs nightly on the Delta's published flows. On the Delta published by the cycle of 1 Dec 2026 18:15 UTC (downloaded from the website), on a desktop PC (WSL, one core): 17 s for both tides (584 points 2 km apart along the 464 channels east of 121.90 degrees W, 4,672 parcels at each tide, 5.9 days of run each), peak memory 0.16 GB. `timescales.json` is 49 kB.

**The water's age over the archive (#167).** With [age] `record_days` = 180, the age run first writes the archive's 2,160 output times (every 2 hours) at the published nodes as day files in the Bay's work dir (12 x 8,166 x 3 float32 a day, 1.2 MB, 212 MB for 180 days, deleted after the run), reading each archived file (about 170 kB, #106's measure) twice. The tracer then holds them besides the published days: about 0.21 GB more memory. Tracing 2,000 parcels back over 180 days rather than 14 takes about 13 times as long at most, about 100 s by the 8 s above, less as parcels leave by the sea. Not yet measured on the runner (no archive here): the first nightly run's log gives `exchange: N days of archive before the published days, in S s`.

## The browser: each reach's days as needed (#133, 29 Nov 2026)

With the Bay mesh rebuilt to 8,429 nodes (#106, #117), the Bay's flow files for the whole window came to about 35 MB before gzip, against 23 MB before. The viewer now fetches each reach's days as the time shown needs them: the days around the time shown first, then the days just ahead. Every day of a reach is fetched only for what needs them all: net flow and the water level less its mean (specification 8.1).

## The browser's memory over the whole window (#182, 30 Nov 2026)

The compute worker's memory, measured in headless Chromium 141 on the live Bay-Delta cycle of 30 Nov 2026 (29 days, 16 Nov to 14 Dec; the main river, its tributaries, the Delta, the canals, the Bay and the coast, all loaded; the plain layer). It is the worker's JavaScript heap plus every ArrayBuffer it holds, the fetched day files and the WebAssembly memory of the engines (CDP `Runtime.getHeapUsage`, its `usedSize` and `backingStorageSize`). The WebAssembly memory never shrinks: what the engines free is used again, so it is the engines' high-water mark.

| | Before (main) | After (#182) |
| --- | --- | --- |
| Opened, every reach in | 56 MB | 60 MB |
| Scrubbing the window, a jump every 6 hours | at most 66 MB | at most 74 MB |
| Playing through the whole window | 348 MB at the end, and growing by about 11.5 MB a day: the engines' copies 226 MB, the files 115 MB | at most 71 MB, flat: the engines' copies 39 MB, the files at most 26 MB |
| A release in the Bay, played 10 days | 286 MB | 206 MB: its days' files 53 MB, kept until it is cleared; the engines 147 MB |

- **Scrubbing** was already bounded before: each jump made fresh engines and let go of the files outside a few days (#133). It now holds three days of files behind the time shown as well, about 12 MB more, so that scrubbing back does not wait for them.
- **Playing** let every day pile up twice, as the fetched file and as the engine's own copy, twice its size. Now the files are held three days either side of the time shown, and the engines keep only the days from just before it.
- **A release** keeps its days' files from its start, about 4 MB a day, since it is replayed from there. Its engines still grew while it played, from 46 MB to 147 MB in ten days. Every crossing of a join between two meshes adds a parcel record and keeps the one that left. At the Golden Gate a parcel near the join crosses back and forth, so the records pile up: 1,000 parcels by a join made 40,000 records in a day in a test. This is not the day files. It wants its own change: let go of the records of parcels that have left (done in #188, below).
- The renderer's whole resident memory, page included, reached 720 MB before and 445 MB after over the play through the window.

## A release's engines while it plays (#188, 30 Nov 2026)

Each time a parcel crossed a join between reaches (two meshes, a network and a mesh, a river and what it feeds), the reach it entered made a record for it and the reach it left kept its old one, marked gone. Now the region lets go of the records of parcels that have left a reach after each exchange (every 300 s of model time). What they carried was already in each reach's running totals, so the mass balance is the same to the last digit; a mesh keeps where each first stranded, for the beach arrivals. A Rust test of a tide across a join between two meshes shows the cause: 200 parcels left 2,408 records after a day, and now never more than 200.

Measured as in #182 (headless Chromium, the live cycle of 30 Nov 2026), on its release alone: 20,000 parcels of a plain tracer released in the Bay off Alcatraz, a day into the window, played 10 days, nothing played or scrubbed before it.

| | Before (main) | After (#188) |
| --- | --- | --- |
| The engines (WebAssembly memory) at the release | 48 MB | 48 MB |
| The engines after 10 days | 147 MB, from day 7 on: 79, 102, 147 MB | 48 MB, flat |
| The worker, files included, at most | 206 MB | 107 MB |
| The renderer's resident memory, at most | 435 MB | 365 MB |

The mass balance read the same on every day before and after (1,000.0 kg released, all of it accounted for), and so did the parcels in each mesh: the run itself is unchanged.

The same with 50 m³ of IFO 180 (48,320 kg, floating, stranding on the shores): the engines went from 67 MB at the release to 119 MB after 10 days before, and to 89 MB now (the strandings kept, and the wind's days). The mass balance closed at 48,320.0 kg on every reading, before and after, with the same 14 beaches reached. The worker as a whole still grows while such a release plays, by its days' files (#182: kept from the release's start), to at most 220 MB, against 250 MB before.

## What-ifs (#130)

A what-if reruns the cycle's own steps on a copy of the region's data: the rivers always, the Delta only where the what-if reaches it, the rest linked in from the live cycle (docs/format.md, "What-ifs"). It runs at low priority, one at a time, inside 6.2 GB (`MemoryMax`; 5.5 GB `MemoryHigh`; the Jones Tract breach was stopped at 4.5), and only while no cycle is running. Its time is recorded in its job (`fdmr_runner.whatif list`); none is measured here yet.

