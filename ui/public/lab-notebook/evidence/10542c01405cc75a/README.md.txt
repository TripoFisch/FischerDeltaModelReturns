# Starting the salinity from the gauges: the hindcast skill check (#192)

## Portable conditional event replays

`conditional_events.toml` prespecifies September 3, October 3 and November 2,
2026, each at 08:00 UTC, with seven days of own-water warmup and fourteen full
days of paired verification. The eight withheld stations and the single
10 km, error-ratio 0.25, 25-hour log-space analysis remain fixed. Missing or
poorly covered stations are retained in the coverage report; no replacement
station is selected after seeing a score.

Run each case with explicit UTC boundaries, for example:

```sh
python tools/validation/assimilation/forecast_origin.py REGION RUN STORE OUTPUT \
  --hydraulics own --origin 2026-09-03T08:00:00Z --end 2026-09-17T08:00:00Z \
  --warmup-days 7 --conditional-observed-boundaries --dsstool /path/to/dsstool
```

All three times must be exact archived hydraulic records: the script never
rounds an origin forward. Only observations at or before the origin enter the
one analysis. Seven days refers to **own-water** warmup; transport first warms
on archived HYDRO from its QUAL start, then transfers conservatively onto the
expanded own grid. The default basename-derived origin and final 21-day solver
window are unchanged when explicit-window options are absent.

These are **conditional initialization tests with observed future boundary
forcing**, not as-issued forecasts. They use frozen current geometry and the
latest observation revisions; neither was necessarily available on the event
date. Daily error scores do not validate tidal peaks or spill-pulse timing.
Per-station analysis/verification coverage and modeled ground wetness accompany
the results. Dry modeled ground does not validate flooding or observed wetness.

The existing `--conditional-observed-boundaries` flag and archived result label
identify retrospective boundary information; they do **not** establish that
every prescribed flow is measured. The archive includes estimated/gap-filled
river inputs and reference DICU drainage components, including the region's
`wetter=false` depletion policy. Interpret the comparisons as conditional on
known archived forcing with mixed provenance. The executed artifacts retain
their original bytes and labels; this qualification does not change a score.

`portable.py pack REGION RUN STORE PACKAGE` freezes the dependency closure:
resolved QUAL inputs, HYDRO, the referenced concentration and operating-rule
DSS files, region geometry/configuration, and a SQLite backup of the read-only
observation source. Freeze the staged inputs before running the experiments.
An optional `--dsstool`, repeated `--runtime-library` and `--runtime-notice`
bundle an explicitly supplied reader and its permitted runtime. Source files
are never edited. `portable.py materialize PACKAGE DESTINATION` verifies all
hashes, flattens QUAL without changing its resolved tables, and relocates only
FILE references in a copied HDF5 operating-rule table. `--run-name
20261119T1200Z-asof` preserves the archived basename for a default-window
regression. Packaging preserves supplied provenance; it cannot establish that
an input was actually available at forecast issue time.

### Results on Bay compute, 4 December 2026 UTC

All three prespecified own-water cases completed. Each retains all eight
withheld gauges and 112 full station-day bins. The single analysis used 34,
32 and 33 of the 35 configured input gauges respectively. The windows do not
overlap each other, but they are not established as independent of the earlier
exploratory HYDRO study or its parameter choices.

| Origin, 08:00 UTC | Mean relative daily-mean error, free → initialized | Reduction across all 14 days | Day 14 reduction | Stations with lower MAE |
|---|---:|---:|---:|---:|
| September 3 | 49.27% → 29.06% | 41.0% | 23.5% | 6/8 |
| October 3 | 30.96% → 15.23% | 50.8% | 43.2% | 7/8 |
| November 2 | 23.06% → 13.74% | 40.4% | 32.3% | 8/8 |

These are errors of matched daily means, with equal station-day weights;
the relative error divides by the observed daily mean. Absolute station-day
MAE also improves: 628.3 → 468.7, 827.9 → 627.0 and 610.2 → 514.5 µS/cm.
The improvement therefore survives this second metric, though a high-EC
station contributes much more to absolute MAE than to the relative score.

The negative results matter. Port Chicago's MAE increases from 1,415.9 to
1,767.6 µS/cm in September and from 2,532.4 to 2,842.9 in October; November
improves only 3.1%. Prisoners Point worsens from 9.47 to 11.40 µS/cm in
September. The remaining gains do not justify enabling an unchanged spatial
update everywhere. Coastal-boundary behavior and localization need a separate
prespecified test. All 3,099 modeled ground cells stay dry in all three cases:
these experiments provide no evidence about flooded-cell EC performance.

![Conditional salinity error and station improvements](../../../docs/quality/salinity-conditional-20261204.png)

Regenerate this figure from the committed station-day rows and station MAEs,
without the model runtime or private archives (requires `matplotlib`):

```sh
python tools/validation/assimilation/plot_conditional.py
```

The default writes `docs/quality/salinity-conditional-20261204.png`.
Use `--output PATH` or `--svg PATH` for an alternate destination or vector copy.
Every lead-day curve is recomputed from all eight withheld station-day rows.

`conditional-event-results.json` retains all withheld station-day values,
per-station analysis and verification coverage (including missing gauges),
pairing/prediction hashes, and full-result hashes/locations.
`conditional-validation-receipt.json` retains source and materialized file
hashes, code and geometry hashes, parity diagnostics, checks and job limits.
The runs used 79.9, 95.4 and 112.1 CPU seconds with peak memory 0.80, 0.93
and 1.05 GiB, each capped at one CPU and 8 GiB. The two standard compute
workers were restored after the experiments.

Before admitting the final two cases, the portable default-window harness
reproduced the actual November 19 reference. The first attempt caught a wrong
observation snapshot: the original reforecast store preceded the published
backfill. The correct store was identified by its recorded SHA256; the failed
comparison is retained. With the exact observations, all effective input and
own-water hashes, free predictions and saved initial/branch states match
exactly. All 3,793 scientific numerical fields pass the prespecified tolerance
`abs(error) <= 1e-12 + 1e-12 * abs(reference)`. The largest changed daily mean
is 3.64 × 10⁻¹² µS/cm. Initialized prediction/final-state hashes differ;
the retained numerical fields pass tolerance. Raw prediction arrays were not
retained for a pointwise comparison, so this is not called bitwise parity.

### Supplemental storm-period check

The user's recent-heavy-rain concern prompted a separately declared follow-up
at **November 17, 2026 08:00 UTC**, ending **December 1 at 08:00 UTC**. Its plan
was frozen before its new scores, after the earlier results were known. The
same settings, eight withheld stations, seven-day own-water warmup and frozen
source inputs were used. It covers the November 18–23 storm and the start of
the November 29–December 3 period. It is not an independent tuning holdout or
a rain-forcing sensitivity test. Its boundary label explicitly distinguishes
measured, estimated and reference components.

The result is mixed. Relative daily-mean EC error improves **18.06% → 12.85%**
(28.9% reduction), but absolute station-day MAE worsens **523.13 → 538.76 µS/cm**
(3.0% higher). Only **four of eight** station MAEs improve. Port Chicago is
3.8% worse, Collinsville 14.5% worse, Antioch 42.1% worse and Jersey Point
25.9% worse. The relative improvement declines from 70.0% on day 1 to 19.5%
on day 7 and 3.3% on day 14; day 10 is 6.0% worse.

There are **110 of 112** scoreable station-day bins. Bacon Island has only
40 and 46 finite quarter-hour observations on lead days 3 and 4, below the
unchanged 48-sample requirement; those gaps remain in coverage. No station was
replaced. All 3,099 modeled ground cells remain dry, so even this storm-period
case does not validate inundation or direct rainfall-driven ponding.

`storm-followup-results.json` retains the station-day scores, coverage, budgets
and paired-state evidence. `storm-followup-receipt.json` retains the supplemental
plan, source types, hashes and resource receipt. The run used 115.8 CPU seconds
and 1.11 GiB peak memory under the same one-CPU/eight-GiB cap; both standard
workers were restored. This strengthens the case for investigating boundary
behavior and spatial corrections before enabling production assimilation.

### Fixed storm-diagnosis sensitivities

`storm_diagnosis_plan.json` fixed four variants before their new scores: the
original 25-hour/error-ratio 0.25 analysis, error ratio 1, a 12.5-hour analysis
window, and both changes. All retain the 10 km spatial scale, the same eight
withheld gauges, identical own water and one update at the exact origin.
November 17, October 3 and November 2 were followed by a reserved September
17–October 1 window with no intervening parameter changes. That reserved
window was unscored in this phase; legacy exploration still prevents claiming
untouched independent validation. All use historical mixed-source boundaries.

The alternatives do **not** repair the storm regression. Absolute MAE of the
matched daily means, in µS/cm, is:

| Origin | Free | Original | Error ratio 1 | 12.5-hour window | Both changes |
|---|---:|---:|---:|---:|---:|
| November 17 | 523.13 | 538.76 | 543.28 | 543.19 | 547.27 |
| October 3 | 827.92 | 626.95 | 652.52 | 626.22 | 647.59 |
| November 2 | 610.15 | 514.47 | 516.81 | 508.24 | 511.21 |
| September 17, reserved | 797.69 | 605.81 | 642.10 | 630.12 | 655.54 |

All three alternatives also increase relative error on the storm and reserved
windows. A shorter window helps November 2, but the small October improvement
in absolute daily-mean error accompanies worse relative and quarter-hour
errors. During the storm, pooled quarter-hour MAE is 643.04 free, 653.70 original,
657.45 with ratio 1, 656.78 with the shorter window and 660.40 with both changes.
No candidate warrants promotion. A day-14-only selection would obscure this:
ratio 1 raises storm day-14 relative skill from 3.3% to 5.6% while worsening
the full-window errors.

The original storm analysis harms 49 of 110 scoreable station-days: 45
increments reinforce the free run's error and only four overshoot it.
Port Chicago initially receives a helpful **+407 µS/cm** update, but the
evolved initialized branch is **300 µS/cm fresher** than the free branch
116.5 hours later. This is evidence that the benefit changes as the spatial
correction travels through the network; it does not identify a unique path
or prove the coastal boundary is wrong. Increasing the error ratio also
changes spatial weights: Collinsville's immediate freshening grows from
580 to 598 µS/cm, so it is not a uniform weakening of the whole update.
Separate boundary-gradient, flow, geometry and transport tests are needed.

`storm-diagnosis-results.json` preserves every withheld station-day, matched
quarter-hour station metrics, lead scores, coverage, increment propagation
and EC-volume budgets. All 3,099 ground cells remain dry. The source and
runtime hashes, fixed plan and three exact original-baseline parity checks
are in `storm-diagnosis-receipt.json`. The first three events used 404.8 CPU
seconds and 1.12 GiB peak memory; the reserved event used 112.8 CPU seconds
and 0.86 GiB. Each job was capped at one CPU and 8 GiB; its standard worker
was restored afterward. No production setting changed.

Replay a named case using the previously materialized, frozen input closure:

```sh
python tools/validation/assimilation/storm_diagnosis.py replay \
  tools/validation/assimilation/storm_diagnosis_plan.json storm_nov17 \
  /path/to/frozen /path/to/results/storm_nov17.json
```

Each replay also saves an NPZ with quarter-hour predictions, verification,
boundary EC and station-channel flows. Recreate the committed summary from
the four full results and neighboring hash-verified NPZ files:

```sh
python tools/validation/assimilation/summarize_storm_diagnosis.py \
  tools/validation/assimilation/storm-diagnosis-results.json \
  /path/to/results/storm_nov17.json /path/to/results/oct03.json \
  /path/to/results/nov02.json /path/to/results/reserved_sep17.json
```

## Archived storm forecast, 3 December 2026

`forecast_origin.py REGION RUN STORE OUTPUT` now compares free and initialized
transport at the supplied run's actual forecast origin, on identical archived
forecast flows and boundary inputs. It uses a read-only observation store and
excludes observations after the origin before rounding them onto the model grid.
The initialized branch starts from the free branch's saved state, 25 hours
before analysis. All eight verification stations are withheld from analysis.

The November 19 12:00 UTC case ends December 3 08:00 UTC: **332 hours**, four
hours short of fourteen full days. After backfilling the configured CDEC
stations in a scratch store, 34 of 35 analysis gauges were usable. There were
111 held-out station-days, with seven stations on day1 and eight thereafter.
The final daily bin covers 20 hours. Results are in
`forecast-origin-results.json`; this is one forecast event, not a new calibration.

| Withheld station | Free daily-mean MAE, µS/cm | Initialized MAE, µS/cm |
|---|---:|---:|
| Old River at Bacon Island | 170.9 | 47.8 |
| Middle River at Middle River | 113.7 | 44.6 |
| San Joaquin at Prisoners Point | 75.3 | 35.8 |
| Sacramento at Port Chicago | 1606.6 | 1611.7 |
| Sacramento at Collinsville | 1197.6 | 1164.6 |
| Sacramento at Emmaton | 490.5 | 422.0 |
| San Joaquin at Antioch | 1030.7 | 928.3 |
| San Joaquin at Jersey Point | 297.3 | 228.4 |

Mean absolute relative error over the held-out stations improved by 49.2%
on day1, 62.2% on day2, 46.4% on day7 and 4.5% in the final partial day14.
Only two of eight stations improved in that last bin. Starting from the
gauges helps substantially in this event's interior Delta, but cannot remove
later forcing errors or the Port Chicago problem. The first attempt had only
eight usable analysis gauges and was worse late in the forecast, showing why
input availability must be part of the operational gate.

This is our transport conditional on DSM2 forecast hydraulics. It does not
validate initialization on the expanded own-solver grid. Pre-origin readings
are their latest revisions; historical receipt times are unavailable. The
forecast inherits the original reforecast's missing weather archives and
other forcing assumptions. Keep production assimilation disabled pending
multiple forecast events, independent stations, and an own-solver comparison.

## Expanded own-water forecast, 3 December 2026

The same November 19 origin now also runs on our operated Saint-Venant solver:
484 nodes, 553 channels, ten tidal pools (including McCormack-Williamson),
the 49 km carried Cosumnes, and 3,099 flooded-ground cells. The solver starts
November 12 at 08:00 UTC, 172 hours before the forecast origin. EC warms on
HYDRO only before this window, then transfers conservatively to the expanded
grid. Both forecast branches use exactly the same own water, forcing and saved
free state. Only the initialized branch receives the one analysis at the origin.

`forecast_origin.py REGION RUN STORE OUTPUT --hydraulics own --solver-days 21`
uses the same preparation, expansion, operating rules and transport as the
production shadow. The default remains the DSM2-water experiment. Supply an
immutable scratch observation store; the script opens it read-only, without a
long transaction or migrations. Production `[assimilation] use` remains false.

The result is `own-forecast-origin-results.json`; the eight-station summary is
`own-forecast-origin-stations.csv`. There are 34 usable analysis gauges out of
35, eight withheld stations, and 111 station-day bins. The actual forecast is
**332 hours**; the final bin has **20 hours**. Each daily and station aggregate
explicitly records its partial bins.

| Withheld station | Free daily-mean MAE, µS/cm | Initialized MAE, µS/cm |
|---|---:|---:|
| Old River at Bacon Island | 172.0 | 47.4 |
| Middle River at Middle River | 114.1 | 44.6 |
| San Joaquin at Prisoners Point | 75.6 | 36.0 |
| Sacramento at Port Chicago | 1594.5 | 1601.1 |
| Sacramento at Collinsville | 1191.6 | 1146.0 |
| Sacramento at Emmaton | 497.0 | 425.5 |
| San Joaquin at Antioch | 1036.7 | 911.6 |
| San Joaquin at Jersey Point | 300.0 | 225.2 |

The held-out mean relative error improves by 56.8% on day 1, 61.4% on day 2,
47.3% on day 7, and 4.4% in the partial final bin. Seven of eight stations
improve over all available daily means. Port Chicago is slightly worse, and
only two stations improve in the final bin. These are paired initialization
gains on one event, not evidence that later boundary errors have been solved.

The analysis removes 3.4306 × 10¹¹ **µS/cm·m³** of the transported EC-volume
proxy. The existing fields named `salt_added` and `assimilated` measure this
concentration-volume quantity; they are **not kilograms of physical salt**.
Each JSON budget records `quantity`, `units` (`uS/cm*m3`) and its exact begin/end
times and records. Boundary fluxes cover `(begin,end]`. The free budget begins
at the solver restart; the initialized budget begins at the later saved branch.
Throughput normalization uses `abs(in) + abs(out)` and is null when that sum is
zero. The reviewed artifact's metadata refresh preserves the executed
`code_sha256` separately from `metadata_refresh.formatter_sha256`; no forecast
was rerun or numerical result changed by that annotation.
After subtracting that increment, the analysis branch's budget residual is
2.39 × 10⁻⁸ of its maximum starting/ending proxy inventory. The free run's
absolute normalized residual is 1.15 × 10⁻⁷. The transfer residual is
0.00098 µS/cm·m³ against an initial inventory of 8.6307 × 10¹² µS/cm·m³.

Both flooded-ground blocks stayed dry throughout this event (their complete
water-volume hashes match zero arrays); the tidal pools were included. Active
flooded-bank exchange and independent basin restarts are covered by regression
tests, not validated by this dry-ground event. Direct optimal interpolation
updates channels, junction concentrations and well-mixed pools; flooded cells
receive changes through later physical exchange.

Snapshots now independently copy each basin's water and EC. Before the fix,
advancing the free branch could replace the saved branch's basin state.
Regression tests cover that failure, identical complete final states with no
analysis observations, future-observation invariance, withheld verification
invariance, increment accounting, partial-day reporting, and unchanged default
shadow/publication behavior.

The result includes hashes of effective inputs, observations, saved states,
own-water fields, code, native solver, geometry and archived run files. All
100 quarter-hour samples before analysis agree exactly between branches.
A second replay of this same origin reproduces both prediction hashes,
effective inputs, own-water hashes, budgets, analysis logs and scored rows
exactly; it is a reproducibility check, not another independent event.
Pre-origin observations remain latest revisions, and the supplied archive's
weather and other forcing gaps remain. Other available November 30 study
folders lack an exact independent forecast-issue manifest; the oracle variants
are not independent forecast origins. Multiple verified origins and an active
floodplain event remain prerequisites for promotion.

## Earlier known-flow diagnostic (2 December; historical)

The following methods and results preserve the December 2 diagnostic. Its
publication gate and status statements describe that date. Own-water salinity
publication and the December 3 archived-origin evidence above supersede them.

Does a forecast on our own transport block do better when it starts from the gauges' salinity than from the model's own state? This check answers that on the Delta's network. It runs on a finished live run, against gauges the analysis never saw.

- **The maths:** `fdmr_plugins.transport.assimilate`, optimal interpolation along the channels.
- **The region's side and this check:** `fdmr_runner.assimilation`.
- **The gauges:** `regions/sf-bay-delta/dsm2.toml`, `[assimilation]`.

## What it does

1. **The free run.** Our block carries EC over a live run's whole HYDRO tidefile from QUAL's start, with QUAL's own inputs. That is the run's ~120 days on measured inputs, then its 14-day forecast.
2. **The forecasts.** Every 3 days, from 30 days in (the spin-up) up to the run's own time, a 14-day forecast starts from the gauges, in each way asked:
   - `once`: one analysis at the forecast's start, as a live cycle would make it;
   - `cycled`: three analyses a day apart, the last at the forecast's start.
   Each way is a mode, a correlation length and a base (the conductance whose excess is corrected in log space).
3. **The analysis.** Each gauge's tidal-day mean (25 h) is compared with the model's at the same times. The log ratio of their excess over the base is spread along the channels with correlation exp(−s/L). One gauge's correction is 1/(1 + r) of its error at the gauge, with r = 0.25. A gauge more than a factor of 3 off is taken for a fault.
4. **The score.** At each gauge, the forecast's daily mean is compared with the measured daily mean, lead day by lead day, over the same 15-minute readings. The free run is scored on the same days. Errors are relative, |model − measured| / measured. Skill = 1 − assimilated error / free error.
   - **Held out**, never given to the analysis: the validation page's five EC checks (Port Chicago, Collinsville, Emmaton, Antioch, Jersey Point) and three interior stations (Old River at Bacon Island, Middle River at Middle River, Prisoners Point). The output gives each one's distance along the channels to the nearest gauge given.
   - **Given:** 35 CDEC conductance stations across Suisun Marsh, the Sacramento, the central and south Delta and the San Joaquin. Their scores show only what the analysis did.

## Limits

- **The flows are the run's own.** They come from HYDRO on measured inputs up to the run's time and on the forecast's inputs after it. A forecast day that ends before the run's time is scored on known flows (`held_out_known_flows`). It tells how long a corrected start lasts, not how the forecast's own inputs err.
- **The salt is our block's, not DWR's QUAL.** QUAL publishes the Delta's salinity and cannot start from an analysed state. The default (`use = false`) is unchanged.
- **The settings are FDMR's starting choices.** They are L = 10 km, r = 0.25, base 100 µS/cm (just under the Sacramento's own conductance at Hood) and a 25-hour window. The check tries other lengths and base 0 beside them. None is fitted to the held-out gauges.

## Runner commands

These are for the coordinator. Run one job at a time, as fdmr, capped at 3 GB and niced. Only Python changes, so the runner's installed `fdmr_py` is enough. The live store is only read: `--fetch` backfills the gauges' conductance from CDEC into a scratch store of the check's own. The run folder is hard-linked first, so a cycle's pruning cannot take the tidefile away mid-job; it costs no disk. QUAL's own inputs are read at the start from the original folder, so start within a few hours of the cycle that made it.

From a checkout on the PC, the branch's code into the container:

```sh
git fetch origin && git archive origin/claude/assim-192 python regions tools/validation/assimilation |   ssh webserver "pct exec 705 -- su fdmr -c 'rm -rf /tmp/fdmr-192 && mkdir -p /tmp/fdmr-192 && tar -x -C /tmp/fdmr-192'"
```

Then in CT 705, as root:

```sh
# 0. The newest finished run, hard-linked.
RUN=$(ls -1d /srv/fdmr-data/delta/sf-bay-delta/runs/2* | grep -v asof | tail -1); echo "$RUN"
mkdir -p /srv/fdmr-data/scratch/assim192 && cp -al "$RUN" /srv/fdmr-data/scratch/assim192/$(basename "$RUN")
chown -R fdmr:fdmr /srv/fdmr-data/scratch/assim192
R=/srv/fdmr-data/scratch/assim192/$(basename "$RUN")

# 1. The check: five ways, about 30 forecasts each (estimated 1-2 hours, under 2 GB).
systemd-run --unit=fdmr-assim192 --uid=fdmr --gid=fdmr -p MemoryMax=3G -p Nice=15 \
  --setenv=PYTHONPATH=/tmp/fdmr-192/python --working-directory=/tmp/fdmr-192/python \
  /bin/sh -c "/home/fdmr/venv/bin/python -m fdmr_runner.assimilation skill ../regions/sf-bay-delta \
    $R /srv/fdmr-data/scratch/assim192/gauges.sqlite \
    /srv/fdmr-data/scratch/assim192/skill_192.json --fetch \
    --ways once:10000:100,cycled:10000:100,once:5000:100,once:20000:100,once:10000:0 \
    > /srv/fdmr-data/scratch/assim192/skill_192.log 2>&1"
```

Watch it with `journalctl -u fdmr-assim192 -f` or `tail -f /srv/fdmr-data/scratch/assim192/skill_192.log`. The log prints the free run's time first. If that is over 10 minutes, stop the job (`systemctl stop fdmr-assim192`) and rerun with `--every-days 6`.

Please drop `skill_192.json` and `skill_192.log` into the notes folder. The log ends with the tables for this README. Then remove the scratch folder (`rm -rf /srv/fdmr-data/scratch/assim192 /tmp/fdmr-192`).

## The rule for the default

`use` stays false unless the held-out gauges' mean relative error is clearly lower than the free run's at lead days 0 to 2, by 10% or more, in one way, and no worse than 2% at any later lead day. It must also hold on the known-flows forecasts alone. Even then, switching it on needs our block to publish the Delta's salinity, the `ours` version's, in place of QUAL's on our flows (#214).

## Results from 2 December (historical)

Run 20261202T0023Z, with measured inputs to 2 Dec 2026 00:23 UTC. There were 30 forecasts of 14 days, every 3 days from 3 Sep to 29 Nov 2026, each made in five ways. The whole check took 3,500 s on the runner: the free run took 189 s and each way 11 to 12 minutes. The summaries are in `results.json`, the check's output without each forecast's innovations.

- **The gauges given.** 42 of the 43 gauges had readings. Montezuma Slough at Beldon Landing had none in the period, so at most 34 gauges were given. Each analysis used 22 to 34 of them, 33 on average. The others were left out under the rules above: too few readings, a fault, or at or below the base.
- **The mass check.** The salt closes in every branch to under 5 × 10⁵ of the network's ~10¹³, a few parts in 10⁸. The analyses' own salt is counted.

### Verdict: it passes the rule, and `use` stays false

- **Lead days 0 to 2.** In every way, the held-out gauges' mean relative error falls by 31% to 59%. The rule asks for 10%.
- **Later lead days.** By day 13 the error is still 20% to 31% lower. The rule asks for no worse than 2%.
- **Known flows alone.** The same holds on known flows, at days 0 to 2 and later.
- **Why `use` stayed false on December 2.** At that time our block did not yet publish the Delta's salinity, the publication prerequisite tracked in #214.

That historical diagnostic left the default unchanged and supported proceeding
with #214's publication work. Own-water salinity is now published. Assimilation
still stays off because current evidence has only one verified forecast origin,
slightly worse Port Chicago errors, dry floodplains, and missing forecast forcing;
the historical publication prerequisite is no longer the current reason.

### Held-out gauges, all five ways

This is the mean relative error of the daily mean, with the skill in brackets. n is 239 forecast-days at day 0, falling to 208 at day 13.

| lead day | free | once 10 km, base 100 | cycled 10 km, base 100 | once 5 km, base 100 | once 20 km, base 100 | once 10 km, base 0 |
|---|---|---|---|---|---|---|
| 0 | 0.328 | 0.164 (+0.50) | 0.134 (+0.59) | 0.209 (+0.36) | 0.160 (+0.51) | 0.167 (+0.49) |
| 1 | 0.315 | 0.166 (+0.47) | 0.142 (+0.55) | 0.209 (+0.34) | 0.159 (+0.50) | 0.168 (+0.47) |
| 2 | 0.316 | 0.178 (+0.44) | 0.158 (+0.50) | 0.219 (+0.31) | 0.169 (+0.47) | 0.179 (+0.43) |
| 3 | 0.321 | 0.188 (+0.42) | 0.173 (+0.46) | 0.229 (+0.29) | 0.178 (+0.45) | 0.190 (+0.41) |
| 4 | 0.311 | 0.188 (+0.40) | 0.175 (+0.44) | 0.225 (+0.28) | 0.176 (+0.43) | 0.189 (+0.39) |
| 5 | 0.314 | 0.196 (+0.37) | 0.184 (+0.41) | 0.232 (+0.26) | 0.184 (+0.41) | 0.197 (+0.37) |
| 6 | 0.319 | 0.205 (+0.36) | 0.196 (+0.39) | 0.239 (+0.25) | 0.193 (+0.40) | 0.206 (+0.35) |
| 7 | 0.306 | 0.200 (+0.35) | 0.192 (+0.37) | 0.231 (+0.24) | 0.188 (+0.39) | 0.201 (+0.34) |
| 8 | 0.308 | 0.206 (+0.33) | 0.201 (+0.35) | 0.237 (+0.23) | 0.194 (+0.37) | 0.207 (+0.33) |
| 9 | 0.313 | 0.214 (+0.32) | 0.210 (+0.33) | 0.244 (+0.22) | 0.203 (+0.35) | 0.215 (+0.31) |
| 10 | 0.299 | 0.205 (+0.32) | 0.201 (+0.33) | 0.234 (+0.22) | 0.194 (+0.35) | 0.205 (+0.31) |
| 11 | 0.302 | 0.212 (+0.30) | 0.209 (+0.31) | 0.239 (+0.21) | 0.200 (+0.34) | 0.212 (+0.30) |
| 12 | 0.304 | 0.218 (+0.28) | 0.216 (+0.29) | 0.243 (+0.20) | 0.208 (+0.32) | 0.219 (+0.28) |
| 13 | 0.289 | 0.209 (+0.28) | 0.206 (+0.29) | 0.232 (+0.20) | 0.199 (+0.31) | 0.209 (+0.28) |

The assimilated forecast was nearer the measured daily mean than the free run on 71% to 80% of forecast-days, at every lead day and in every way.

### Known flows, bias and the gauges given

The first two ways, at a few lead days:

| lead day | known flows: n, free → once (skill) | known flows: cycled (skill) | held-out bias: free → once / cycled | given: free → once / cycled |
|---|---|---|---|---|
| 0 | 239, 0.328 → 0.164 (+0.50) | 0.134 (+0.59) | +0.279 → +0.105 / +0.074 | 0.243 → 0.098 / 0.081 |
| 1 | 240, 0.315 → 0.166 (+0.47) | 0.142 (+0.55) | +0.269 → +0.108 / +0.083 | 0.240 → 0.127 / 0.113 |
| 2 | 231, 0.324 → 0.180 (+0.44) | 0.159 (+0.51) | +0.272 → +0.120 / +0.098 | 0.240 → 0.147 / 0.135 |
| 3 | 231, 0.321 → 0.188 (+0.42) | 0.173 (+0.46) | +0.275 → +0.124 / +0.103 | 0.242 → 0.162 / 0.151 |
| 7 | 224, 0.306 → 0.200 (+0.35) | 0.192 (+0.37) | +0.262 → +0.132 / +0.114 | 0.241 → 0.184 / 0.179 |
| 13 | 208, 0.289 → 0.209 (+0.28) | 0.206 (+0.29) | +0.243 → +0.138 / +0.125 | 0.242 → 0.199 / 0.195 |

- **Known flows are nearly everything.** 3,111 of the 3,143 held-out forecast-days are on known flows, because the gauges' readings end at the run's time. The check therefore cannot score how the forecast's own inputs err. #214's ledger will, once the assimilated version runs live.
- **The error is mostly a bias.** The free run reads about 27% too salty at the held-out gauges, much as #156 found our block saltier than QUAL in the interior. The analysis takes most of that away at the start: about 60% with `once` and 75% with `cycled`. About 40% of what it removes has come back by day 13, as the flows and the boundaries pull the block back toward its own balance. A forecast from the gauges corrects the start, not the block.

### Each held-out gauge

Mean relative error over lead days 0 to 2 (88 to 90 forecast-days each), with the distance along the channels to the nearest gauge given:

| gauge | nearest given | free | once 10 km | cycled 10 km | once 5 km | once 20 km | once 10 km, base 0 |
|---|---|---|---|---|---|---|---|
| Old R at Bacon Island | 5.5 km | 0.217 | 0.088 | 0.059 | 0.125 | 0.078 | 0.085 |
| Middle R at Middle River | 8.2 km | 0.164 | 0.118 | 0.093 | 0.135 | 0.118 | 0.109 |
| San Joaquin R at Prisoners Point | 6.6 km | 0.145 | 0.081 | 0.071 | 0.106 | 0.077 | 0.070 |
| Sacramento R at Port Chicago | 8.9 km | 0.119 | 0.128 | 0.122 | 0.126 | 0.145 | 0.129 |
| Sacramento R at Collinsville | 5.0 km | 0.198 | 0.113 | 0.100 | 0.127 | 0.105 | 0.111 |
| Sacramento R at Emmaton | 2.3 km | 0.928 | 0.493 | 0.436 | 0.597 | 0.470 | 0.513 |
| San Joaquin R at Antioch | 10.4 km | 0.443 | 0.230 | 0.205 | 0.315 | 0.205 | 0.241 |
| San Joaquin R at Jersey Point | 2.2 km | 0.342 | 0.103 | 0.070 | 0.171 | 0.101 | 0.110 |

### What the ways show

- **Cycled versus once.** Cycled is the best way for the first days: 0.134 against once's 0.164 at day 0. By day 7 the two are within 0.01.
- **The correlation length.** 20 km holds up best late, at 0.199 by day 13. 5 km is clearly the weakest. The held-out gauges are 2 to 10 km from the nearest gauge given, so a 5 km correlation reaches them only in part. These are comparisons, not a fit: the settings stay as they are, and #214's live trial is the place to choose.
- **Base 100 versus base 0.** Nearly the same here: 0.164 against 0.167 at day 0. The held-out gauges are mostly in salty water. The base matters for fresh water beside a salty gauge, as in the synthetic test, and it costs nothing here.
- **Port Chicago.** It is the one gauge the analysis makes slightly worse, in every way: 0.119 becomes 0.122 to 0.145. It is the most seaward held-out gauge, where the free run is already at its best and the sea boundary close by soon sets the salt. A correction carried from Mallard Island adds little there.
- **Emmaton.** The free run is worst here, 93% off. The analysis halves that, but it stays 44% to 60%. Emmaton is near the salt's landward edge, where the daily mean changes by large factors, so relative errors run high.
- **Corrections held at a factor of 3.** On the excess over the base, some given gauges are more than a factor of 3 off even when their raw readings are not. In the `once` forecasts, this happened at Rough and Ready Island in 14 of the 30, at Rio Vista in 9 and at Garwood Bridge in 7. The correction there is held at a factor of 3, by design.
