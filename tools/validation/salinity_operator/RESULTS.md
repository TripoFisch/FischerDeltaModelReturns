# Station sampling and initialization: six conditional salinity cases

Once-at-origin initialization substantially reduces aggregate error in five of six cases and improves 37 of 48 station-event daily MAEs. It worsens 11, including large western-station harms. Three pre-origin analyses improve only three aggregates against once, and worsen the other three. Neither shorter localization nor endpoint-cell innovations supplies a general cure. The production defaults remain unchanged.

These are reused or previously exposed historical cases with known future forcing, latest-revised observations, old depth-averaged geometry, prescribed land and the old frozen Martinez boundary. The four October–November cases have been repeatedly studied. September 3 has an earlier conditional-study launch; September 18 overlaps a September 17 diagnostic and the period may also appear in rolling assimilation. None is untouched, as-issued or probabilistic forecast validation.

The first plan fixed five physical states (free; legacy or endpoint-cell analysis, each at 10 km or 5 km) and two output operators. The separate cycling plan fixed the existing 10 km setting and analyses at origin−48 h, origin−24 h and origin before the first factorial scores were read. Every analysis uses only the given gauges through its time; all eight target series and locations are excluded. No setting was selected from target performance.

## Aggregate and week-two results

Daily MAE is the absolute error of accepted station-day means, in µS/cm. At least 48/96 shared quarter-hours are required. These tables use the model-only common mask and the existing legacy output operator. A lower value is better. Three analyses means cycling at the fixed existing 10 km setting.

| Case | Free | Once 10 km | Once 5 km | Three analyses 10 km | Week two free | Week two once | Week two cycling |
|---|---:|---:|---:|---:|---:|---:|---:|
| sep03 | 628.283 | 468.735 | 514.230 | 455.264 | 663.251 | 529.966 | 520.515 |
| sep18 | 819.750 | 577.084 | 653.099 | 555.933 | 917.089 | 734.499 | 720.771 |
| oct03 | 827.922 | 626.952 | 685.030 | 614.781 | 805.385 | 639.231 | 635.479 |
| reserved_oct18 | 591.128 | 581.549 | 556.707 | 593.837 | 517.532 | 494.368 | 500.261 |
| nov02 | 610.151 | 514.468 | 555.829 | 543.782 | 677.376 | 614.278 | 637.053 |
| storm_nov17 | 523.133 | 538.757 | 526.347 | 547.715 | 453.270 | 488.643 | 497.558 |

The once-at-origin improvement persists into days 8–14 in five cases, but the storm week-two MAE increases from 453.270 to 488.643 µS/cm; cycling raises it to 497.558. Relative daily MAE improves in all six once-initialized cases, including the storm, illustrating how fresh stations and salty western stations weight different objectives. Absolute errors and every local harm remain visible.

## Simple controls on their own shared support

The following panel additionally requires all three causal controls. Its mask differs from the preceding table. Persistence uses the last reading at/before origin no older than one hour; the preceding 25-hour mean requires at least half its samples; the prior 24-hour pattern repeats the 96 slots ending at origin. These use pre-origin target data, so they are strong site-specific forecast controls, while model assimilation excludes these targets.

| Case | Free | Once 10 km | Cycling 10 km | Persistence | Preceding 25 h mean | Prior 24 h repeat |
|---|---:|---:|---:|---:|---:|---:|
| sep03 | 627.116 | 467.896 | 454.286 | 348.396 | 440.423 | 434.554 |
| sep18 | 819.279 | 576.798 | 555.635 | 315.156 | 216.929 | 220.572 |
| oct03 | 826.262 | 625.385 | 613.196 | 375.755 | 430.001 | 430.034 |
| reserved_oct18 | 590.594 | 580.218 | 592.162 | 489.959 | 452.897 | 456.089 |
| nov02 | 618.565 | 523.143 | 552.526 | 880.578 | 536.966 | 527.239 |
| storm_nov17 | 522.931 | 538.589 | 547.572 | 586.716 | 552.466 | 547.025 |

All three simple controls beat once/cycled initialization in the first four windows. Once beats all three in November 2 and the storm; cycling loses that November advantage and narrowly loses to the prior-day repeat in the storm. Better than the uninitialized solver is therefore an insufficient acceptance standard.

## Sampling, spatial influence and tidal behavior

The explicit API preserves old three-item stations and default Transport.at interpolation. A channel_cell samples the finite-volume mean containing the coordinate; junction samples the mixed endpoint and requires an exact endpoint. Pools have an explicit pool_mean. The driver and assimilation use the same selected operator. Existing interior interpolation and station coordinates are unchanged in this experiment.

Changing only output sampling modifies free-run aggregate daily MAE by about 0.17–4.47 µS/cm, much less than initialization. It materially changes some Emmaton quarter-hour/tidal diagnostics without changing physical state. Endpoint-cell innovations at fixed 10 km alter aggregate daily MAE by less than 0.5 µS/cm. The 5 km sensitivity improves two aggregate absolute scores against 10 km and worsens four; it is not a generally superior localization.

| Case | Emmaton free M2 amplitude ratio, junction | Free ratio, channel end cell | Once 10 km ratio, junction | Once peak lag h (negative = early) |
|---|---:|---:|---:|---:|
| sep03 | 7.758 | 6.236 | 6.243 | -0.931 |
| sep18 | 6.238 | 5.043 | 5.070 | -1.005 |
| oct03 | 2.417 | 1.932 | 2.051 | -1.615 |
| reserved_oct18 | 2.269 | 1.792 | 2.050 | -2.001 |
| nov02 | 2.862 | 2.245 | 2.787 | -2.334 |
| storm_nov17 | 2.635 | 2.129 | 2.430 | -1.970 |

The M2 diagnostic fits one fixed basis with a trend and 24-hour terms, on shared timestamps. It is descriptive and does not alter predictions. Both operator representations retain substantial amplitude/phase error. A channel-cell mean is not automatically an instrument-equivalent reading or the moving parcel sampled by raw DSM2 QUAL; this comparison cannot identify the residual as hydraulic, dispersion or layering error by itself.

## All station-event daily harms

Each change below is candidate minus comparator in µS/cm; positive means harm. The full archive also retains all daily, lead-regime and flow-regime scores, both output operators, both analysis operators and every declared contrast.

| Case | Station | Once 10 km minus free | Once 5 km minus once 10 km | Cycling minus once 10 km |
|---|---|---:|---:|---:|
| sep03 | Old R at Bacon Island | -33.098 | +5.735 | +6.414 |
| sep03 | Middle R at Middle River | -0.461 | -3.660 | +1.135 |
| sep03 | San Joaquin R at Prisoners Point | +1.936 | -2.301 | -0.065 |
| sep03 | Sacramento R at Port Chicago | +351.692 | -171.296 | +2.792 |
| sep03 | Sacramento R at Collinsville | -527.298 | +143.759 | -6.524 |
| sep03 | Sacramento R at Emmaton | -194.300 | +61.625 | -18.000 |
| sep03 | San Joaquin R at Antioch | -625.398 | +235.730 | -50.867 |
| sep03 | San Joaquin R at Jersey Point | -249.452 | +94.364 | -42.660 |
| sep18 | Old R at Bacon Island | -23.337 | -13.433 | +3.992 |
| sep18 | Middle R at Middle River | -2.978 | -2.797 | -5.037 |
| sep18 | San Joaquin R at Prisoners Point | -19.997 | +5.042 | -2.055 |
| sep18 | Sacramento R at Port Chicago | +354.425 | -127.141 | -3.296 |
| sep18 | Sacramento R at Collinsville | -783.007 | +251.494 | -23.742 |
| sep18 | Sacramento R at Emmaton | -283.208 | +78.128 | -23.828 |
| sep18 | San Joaquin R at Antioch | -831.462 | +290.254 | -64.515 |
| sep18 | San Joaquin R at Jersey Point | -351.761 | +126.577 | -50.723 |
| oct03 | Old R at Bacon Island | -156.505 | +43.979 | -11.924 |
| oct03 | Middle R at Middle River | -20.420 | +4.505 | -9.986 |
| oct03 | San Joaquin R at Prisoners Point | -5.306 | -11.395 | +14.212 |
| oct03 | Sacramento R at Port Chicago | +310.534 | -117.645 | +3.407 |
| oct03 | Sacramento R at Collinsville | -82.815 | -4.477 | +7.352 |
| oct03 | Sacramento R at Emmaton | -389.332 | +125.942 | -41.227 |
| oct03 | San Joaquin R at Antioch | -879.627 | +346.395 | -78.399 |
| oct03 | San Joaquin R at Jersey Point | -384.288 | +77.321 | +19.196 |
| reserved_oct18 | Old R at Bacon Island | -63.398 | +14.125 | -7.491 |
| reserved_oct18 | Middle R at Middle River | +9.427 | -4.756 | -2.998 |
| reserved_oct18 | San Joaquin R at Prisoners Point | -7.579 | +1.410 | -4.614 |
| reserved_oct18 | Sacramento R at Port Chicago | +185.340 | -63.560 | +34.185 |
| reserved_oct18 | Sacramento R at Collinsville | +415.509 | -217.218 | +64.647 |
| reserved_oct18 | Sacramento R at Emmaton | -289.564 | +77.822 | -24.393 |
| reserved_oct18 | San Joaquin R at Antioch | -249.734 | +17.010 | +20.927 |
| reserved_oct18 | San Joaquin R at Jersey Point | -76.638 | -23.564 | +18.045 |
| nov02 | Old R at Bacon Island | -83.887 | +32.553 | -3.857 |
| nov02 | Middle R at Middle River | -45.800 | +26.635 | +3.065 |
| nov02 | San Joaquin R at Prisoners Point | -32.037 | +15.891 | +0.439 |
| nov02 | Sacramento R at Port Chicago | -68.498 | +25.580 | -63.931 |
| nov02 | Sacramento R at Collinsville | -87.939 | +75.282 | +150.396 |
| nov02 | Sacramento R at Emmaton | -176.873 | +57.251 | +54.864 |
| nov02 | San Joaquin R at Antioch | -147.267 | +73.497 | +100.448 |
| nov02 | San Joaquin R at Jersey Point | -123.160 | +24.195 | -6.918 |
| storm_nov17 | Old R at Bacon Island | -67.250 | +6.633 | -1.705 |
| storm_nov17 | Middle R at Middle River | -55.119 | +25.271 | -11.177 |
| storm_nov17 | San Joaquin R at Prisoners Point | -23.082 | +8.162 | -2.984 |
| storm_nov17 | Sacramento R at Port Chicago | +101.827 | -41.538 | +38.903 |
| storm_nov17 | Sacramento R at Collinsville | +87.999 | -35.170 | +11.535 |
| storm_nov17 | Sacramento R at Emmaton | -82.744 | +15.733 | -0.034 |
| storm_nov17 | San Joaquin R at Antioch | +99.787 | -43.741 | +17.539 |
| storm_nov17 | San Joaquin R at Jersey Point | +51.732 | -31.904 | +18.069 |

Port Chicago worsens under once initialization in five cases, by approximately 102–354 µS/cm. October 18 Collinsville worsens by 415.5 µS/cm. In the storm, Port Chicago, Collinsville, Antioch and Jersey Point worsen. Cycling additionally worsens November 2 Collinsville by 150.4, Emmaton by 54.9 and Antioch by 100.5 µS/cm relative to once. These are substantive limitations, not roundoff.

## Physical validity, reproducibility and decision

Every established free and once-10 km control reproduces the earlier traces exactly. Cycling rebuilds the same water arrays and free-origin digest and reruns the once control exactly. All physical outputs are complete, finite and nonnegative; no candidate missingness removes observations. The maximum normalized inventory residual is 1.6434e−9, below the fixed 1e−6 gate. Separate analysis increments are recorded as EC-volume proxies, not kg of salt. No direct basin analysis is applied; basin concentrations change only through physical exchange.

Cycling analysis additions and origin inventory differences are distinct: in September 3 the three updates sum to −655.784 billion EC·m³, while the net origin difference is −666.356 billion after intervening physical exchange. In November 2 they are +312.312 and +227.748 billion. These changes are explicitly accounted, not described as conservative physical salt production or destruction.

An independent NumPy audit imports no research metrics and checks saved masks, quarter-hour/regime errors, accepted daily means, regional aggregates, all declared station/day harms and analysis ledgers: 118,090 checks for the factorial and 109,498 for cycling passed. Each includes 1,104 station-branch-panel rows and 15,410 accepted daily branch rows. Tidal-fit arithmetic is not independently reimplemented in that audit; a separate read-only peer review found no material causality or attribution blocker.

Factorial event CPU totals 944.594 s and cycling 984.373 s; six simultaneous jobs were capped at one CPU and 1.5 GiB each with zero swap. Maximum reported process peak was 1.1 GiB. Source f2 and cycling f3 are frozen separately from postprocessing and later hardening. Full hashes, failed preflights, source bytes, arrays, masks and receipts are in the evidence archive.

The first native preflight exposed an existing isolated-pool dtype defect before any event ran. A subsequent separate hardening patch fixes float accumulation when a pool has external fluxes but no channel openings and adds analytical mass tests. It also validates explicit configured station distances before legacy clamping. The actual-native focused suite passes 134 tests. Broad test collection lacked optional pyproj for an unrelated runoff test; there is no full Python-suite claim. These hardening edits were not retroactively inserted into the scored f2/f3 histories.

Retain the explicit operator API and correctness fixes, keeping defaults. Do not promote shorter localization or cycling from these results. The next scientific comparison should use the improved Martinez boundary with a physically justified state/observation representation, preserve all western and storm harms, and distinguish tidal transport from sampling before changing mixing coefficients. The strong simple baselines and a future availability-controlled test remain required for a credible 14-day claim.
