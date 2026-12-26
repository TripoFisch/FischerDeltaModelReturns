# A prospective salinity contest, with a separate August conditional check

The new three-branch research forecasts were completed and hashed at **2026-12-06 02:54:53 UTC**, before their **December 6 03:00 UTC** origin. Their observations are still pending. The separate August test improves the initialized model, but strong station baselines still win on daily means and in the interior; neither initialization nor the native boundary is promoted.

## New prospective forecasts

| Item | Frozen status |
|---|---|
| Physical branches | Free, once initialized, native-boundary pattern; all eight held stations |
| Forecast support | 1,268 quarter-hours, December 6 03:15–December 19 08:00 UTC |
| Horizon | 13 days 5 hours; final 19 hours of requested 14 days unavailable |
| Observed target pairs | 0 in the initial verification capture; all 1,268 target times pending |
| Initial state correction | Five given gauges pass coverage; other missing/stale/low-cadence gauges remain excluded |
| Original baselines | Store versions preserved separately; sparse/stale sources restrict common support, including western stations |
| Supplemental primary baselines | CDEC native 15 min capture at 2026-12-06 02:58:48 UTC; all eight sites, 9845 future common predictor pairs before target availability |

The supplemental source was captured before the same nominal origin, under the identical 30-minute latency, one-hour persistence age, 50-reading mean, QA and exact-repeat rules. It does not overwrite the model or original store baseline arrays. Later scoring must name the baseline version and use a common mask within that version. Predictor support is not observed verification.

The reviewed 83-file operational forcing closure was copied read-only from completed run20261206T0022Z. The source forecasts were already present before origin; this is a new prospective research prediction, not a reconstruction using future observations and not a production deployment. Source-level forcing accuracy is not established by capture. The 15-minute candidate repeats a pre-origin boundary pattern, changing the forecast pattern as well as cadence. No pure cadence attribution is claimed.

Every native template slot is reconstructed from retained raw timestamps. Seven slots are carried, with maximum age 2,700 seconds; no first-value backfill or carry exceeding six hours is accepted. The largest normalized prospective EC-volume residual is 7.02e-10. The analysis adds 2.11053e+11µS/cm·m³, an EC-volume proxy rather than kilograms of salt.

## August conditional comparison

The metadata-only rule selected August 18 08:00 UTC–September 1 08:00 UTC before model outcomes. It is outside the six recent comparison windows but cannot be called an untouched holdout because broad earlier rolling assimilation may have exposed August. Known future hydraulic/chemical forcing and revised observations make this a conditional hindcast. No localization, station operator, or parameter was tuned to its outcomes.

All three physical branches and all three simple controls share exactly **10,356 quarter-hour station pairs** and **112 accepted station-days**. Daily means require at least 48 common readings. These two metrics measure different errors:

| Branch | Daily-mean MAE (µS/cm) | Quarter-hour MAE (µS/cm) |
|---|---:|---:|
| Free | 407.384 | 471.176 |
| Once initialized | 383.050 | 428.407 |
| Native boundary | 399.361 | 465.236 |
| Persistence | 268.716 | 563.633 |
| Prior 24 h repeat | 375.687 | 654.736 |
| Prior 25 h mean | 380.774 | 593.452 |

Initialization reduces model daily-mean MAE by about 6.0%, but all three simple controls beat it on that metric. Persistence is about 29.8% better. Quarter-hour aggregate scores favor the physical models because large western fluctuations dominate; that does not remove the interior losses or daily bias errors.

## Western, interior and lead panels

| Panel | Pairs | Free | Once | Native | Persistence | Prior 24 h | Prior 25 h |
|---|---:|---:|---:|---:|---:|---:|---:|
| western/all | 3789 | 838.817 | 780.986 | 821.124 | 1405.773 | 1655.419 | 1504.079 |
| interior/all | 6567 | 259.056 | 224.977 | 259.896 | 77.738 | 77.366 | 68.043 |
| all/days 1-3 | 2229 | 339.120 | 277.116 | 335.021 | 504.012 | 382.609 | 445.333 |
| all/days 4-7 | 2951 | 425.406 | 372.736 | 425.953 | 590.835 | 752.824 | 616.275 |
| all/days 8-14 | 5176 | 554.139 | 525.298 | 543.708 | 573.799 | 716.002 | 644.227 |

Values above are quarter-hour MAE inµS/cm on the same mask. Interior once-initialized MAE 224.977 remains far worse than the 25-hour mean 68.043. Native cadence slightly worsens the interior and the days 4–7 aggregate.

## Every station and harm

| Station | Free daily MAE | Once | Native | Persistence | Prior 24 h | Prior 25 h |
|---|---:|---:|---:|---:|---:|---:|
| OBI | 99.857 | 87.803 | 99.853 | 10.308 | 8.392 | 8.428 |
| MDM | 38.840 | 21.923 | 38.840 | 4.564 | 3.039 | 3.071 |
| PPT | 37.750 | 28.126 | 37.750 | 15.040 | 14.614 | 14.631 |
| PCT | 863.104 | 1052.801 | 784.752 | 1662.063 | 2261.992 | 2301.182 |
| CSE | 921.239 | 728.042 | 930.544 | 293.431 | 523.613 | 523.001 |
| EMM | 222.508 | 201.719 | 223.157 | 19.485 | 25.983 | 25.897 |
| ANH | 960.073 | 858.016 | 964.143 | 119.549 | 129.892 | 131.117 |
| JER | 115.699 | 85.969 | 115.852 | 25.286 | 37.974 | 38.863 |

Once initialization harms 17 of 112 station-days and raises Port Chicago daily MAE from 863.104 to 1,052.801 µS/cm. The native branch harms 67 station-days; its Port Chicago improvement masks small losses elsewhere. All 2,108 positive branch-versus-control panel contrasts and all 112 daily rows are retained in `evidence/results-s2/scores.json`; no harmful station/day is dropped.

## Storm evidence

No new independent storm outcome is available. This fixed August window is not the November storm. The previous exposed November 17 regression remains: once-initialized daily MAE 538.757 versus free 523.133 µS/cm, as recorded in the earlier salinity-operator experiment. This experiment neither erases that harm nor calls it a new holdout. Prospective storm verification remains pending.

## Already activated ledger cohort

The separate capture preserves actual nominal issue December 5 21:15 UTC and activation 22:24:41 UTC. It holds default and own-solver predictions at five held sites; PCT/CSE/JER are absent, and no once-initialized/native-cadence branch was issued there. Only **three exact elapsed common pairs, all at EMM**, support a current comparison: MAEdefault 321.892, own 336.237, persistence 740.000, prior 24 h 395.333, prior 25 h 832.617 µS/cm. This sample cannot establish broad western or forecast skill. The future 04 UTC-gated cohort has 87 target times/870 model-station predictions, with 74 pairs having every strict baseline; these remain pending.

## Verification, failures and decision

The independent scalar audit passes **36,918 checks**, reproducing every baseline, shared mask, station/day/lead score and all 2,108 harm rows without importing the producer metrics. A separate peer independently reconstructed the August and issued baselines and the final prospective native template from raw timestamps. Eight focused tests pass from the repository root with importlib mode. Numerical closures are below 2.5e-10 in August and 7.1e-10 prospectively; these are numerical EC-volume checks, not independently measured whole-Delta salt budgets.

Preserved failures: the initial metadata screen used ledgerCLL rather than configuredCSE; this was corrected before outcomes. Prospective s3 stopped before branch predictions because its native array lacked an origin anchor. Superseded s4 was frozen before origin, then peer review identified an interior gap-age/linear-bridge mismatch. s5 uses strict earlier retained raw values, with regressions for stale interior gaps, backfill, future rows and phase. All attempts, declarations and journals remain; corrections preceded prospective target outcomes.

Each physical job used one CPU, one numerical thread, 8 GiB maximum and zero swap under the research slice; the final prospective job used 128.464 CPU seconds and 1.2 GiB peak. The August job used 71.216 CPU seconds and 1.4 GiB peak. No live service or production parameter was changed. Large raw input closures remain hash-bound on compute; the public evidence reproduces scores and source-selection decisions.

**Decision:** retain the frozen prospective predictions and both baseline versions for later exact-time verification; do not promote initialization, native-boundary forecasting or localization. Preserve the western/storm concerns, sparse operational sampling and missing 19-hour horizon. No 14-day forecast-skill claim is available.

## Receipt integrity and CI rechecks

A local arithmetic recheck rewrote only the audit receipt source path. The original compute receipt was restored byte for byte; all 25 checked frozen historical, prospective and supplemental-baseline artifacts retain their prior hashes. The original executed audit source is preserved beside it. The CLI now audits read-only by default, accepts explicit --check/--no-write, and refuses to overwrite any requested receipt path. Twelve focused cases pass, including four CLI receipt-protection cases; a real read-only recheck reproduced all 36,918 scalar checks and left the canonical receipt unchanged.

## Audit execution cost

The audit now materializes each required NPZ array once before the unchanged independent scalar loops. The complete local CLI audit took 0.449 seconds including Python startup/imports and reproduced all 36,918 checks, 10,356 pairs, 112 station-days and 2,108 harms. Every frozen result remained byte-identical. The prior CI command took 194.497 seconds on different hardware/runtime; this is not an isolated speedup ratio. Canonical scientific receipts and the original audit sources remain retained.
