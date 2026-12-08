# Frozen salinity forecast: actual T12 and T13 arrivals

The 24-hour repeat baseline remains best on the latest common support. At the 13:00 UTC cutoff, supplemental MAE is 250.40 µS/cm for repeat, 570.36 for free, 597.03 for native cadence and 613.09 for once initialized. These are descriptive errors over a day-one prefix, not a 14-day skill result.

This completed round audits observations captured by the installed timer at 12:05 and 13:05 UTC. Forecast origin remains December 6, 03:00 UTC. The selection protocol was frozen before new-score inspection; the earlier operational T12 completion/counts were already known and that exposure is disclosed. No provider request, forecast refit, reinitialization, new prediction or promotion occurred.

## Latest common support

MAE in µS/cm. Each row uses exactly the same station/time mask for all six predictors. The original baseline capture and the supplemental pre-origin capture remain separate cohorts.

| Support | Pairs | Free | Once initialized | Native cadence | Persistence | 24-hour repeat | 25-hour mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| T12 supplemental all | 256 | 511.91 | 549.33 | 552.35 | 865.79 | 236.20 | 769.41 |
| T12 supplemental western | 100 | 874.09 | 925.70 | 977.61 | 1843.87 | 522.59 | 1582.21 |
| T12 supplemental interior | 156 | 279.74 | 308.06 | 279.74 | 238.81 | 52.61 | 248.38 |
| T12 original ANH only | 32 | 1055.57 | 1186.64 | 1055.57 | 961.47 | 178.09 | 636.20 |
| T13 supplemental all | 284 | 570.36 | 613.09 | 597.03 | 841.83 | 250.40 | 725.95 |
| T13 supplemental western | 112 | 984.44 | 1042.89 | 1052.07 | 1791.30 | 553.37 | 1484.81 |
| T13 supplemental interior | 172 | 300.72 | 333.22 | 300.72 | 223.57 | 53.12 | 231.81 |
| T13 original ANH only | 36 | 1128.24 | 1261.10 | 1128.24 | 862.11 | 172.31 | 603.58 |

The original cohort has no western common support. All three simple baselines beat all three physical branches on the T13 interior panel. On the supplemental aggregate, initialization and native cadence have MAE harms of +42.73 and +26.67 µS/cm relative to free. Native and free agree to displayed precision on the original ANH cohort; they remain distinct frozen prediction arrays. Tiny positive numerical differences are retained, not filtered.

## Fixed T11 support versus added observations

All 223 supplemental and 27 original T11 pairs remain present with unchanged accepted values. Their scores are unchanged. Thus the change in aggregate errors is entirely a support-expansion effect, not a forecast improvement or an observation-value revision. The following table separates the added pairs.

| Support | Pairs | Free | Once initialized | Native cadence | Persistence | 24-hour repeat | 25-hour mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| Supplemental Fixed T11 | 223 | 441.50 | 472.37 | 486.14 | 913.71 | 229.75 | 837.34 |
| Supplemental Added by T13 | 61 | 1041.41 | 1127.52 | 1002.41 | 579.05 | 325.87 | 318.71 |
| Supplemental Full T13 | 284 | 570.36 | 613.09 | 597.03 | 841.83 | 250.40 | 725.95 |
| Original ANH Fixed T11 | 27 | 867.23 | 995.18 | 867.23 | 1078.48 | 182.52 | 711.07 |
| Original ANH Added by T13 | 9 | 1911.26 | 2058.88 | 1911.26 | 213.00 | 141.67 | 281.12 |
| Original ANH Full T13 | 36 | 1128.24 | 1261.10 | 1128.24 | 862.11 | 172.31 | 603.58 |

| Comparison | Cohort | Retained | Added | Delayed at old cutoff | Newly elapsed | Lost | Accepted-value revisions |
|---|---|---:|---:|---:|---:|---:|---:|
| T11 to T12 | Supplemental | 223 | 33 | 21 | 12 | 0 | 0 |
| T11 to T12 | Original ANH | 27 | 5 | 2 | 3 | 0 | 0 |
| T11 to T13 | Supplemental | 223 | 61 | 21 | 40 | 0 | 0 |
| T11 to T13 | Original ANH | 27 | 9 | 2 | 7 | 0 | 0 |
| T12 to T13 | Supplemental | 256 | 28 | 16 | 12 | 0 | 0 |
| T12 to T13 | Original ANH | 32 | 4 | 1 | 3 | 0 | 0 |

No newly represented station is added in either capture. Every delayed/newly elapsed and lost/revised partition also retains every site, west/interior and lead panel, including empty panels. Raw provider flags and duplicate/revision records remain in each captured response and normalized QA output.

## Station support and missing windows

All accepted target times begin at 03:15 UTC. Latest accepted target times extend to 12:45 UTC. The T13 cutoff includes 40 elapsed target times × 8 stations = 320 opportunities: 284 accepted, 36 missing. T12 has 256 accepted of 288 opportunities. Missing does not mean zero salinity.

| Station | T12 supplemental pairs | T13 supplemental pairs | Latest accepted UTC | T13 elapsed missing | T13 original common pairs |
|---|---:|---:|---|---:|---:|
| OBI | 35 | 39 | 12:45 | 1 | 0 |
| MDM | 33 | 37 | 12:15 | 3 | 0 |
| PPT | 20 | 20 | 08:00 | 20 | 0 |
| PCT | 32 | 36 | 12:00 | 4 | 0 |
| CSE | 35 | 39 | 12:45 | 1 | 0 |
| EMM | 33 | 37 | 12:15 | 3 | 0 |
| ANH | 35 | 39 | 12:45 | 1 | 36 |
| JER | 33 | 37 | 12:15 | 3 | 0 |

PPT still ends at 08:00 UTC; its 20 targets from 08:15 through 13:00 are unavailable. Exact contiguous missing-observation, missing-common-support and baseline/prediction-unavailable windows are retained for every station and cohort. At T13, 1,228 future target times remain unelapsed and are excluded. No qualifying daily means exist; days 2–14 and later grouped lead panels are empty. Storm classification remains unavailable rather than being selected after seeing scores.

## Harms, verification and provenance

T12 retains all 126 original and 360 supplemental harm rows; T13 retains all 126 original and 363 supplemental rows. Rows overlap across station, region and lead groupings and are not independent events. A harm is the original scorer’s strictly positive MAE difference for its declared branch/control pair. Existing v2 independent auditing checks finite scalar metrics to the frozen tolerances, then validates exact published positive-row membership and magnitudes; bounded summation ties are recorded explicitly. No harm threshold, metric, forecast or baseline was changed.

The independent replay passes 147,025 scalar checks: full raw QA/score audits of T11 plus the two new captures, three fixed/previous-vintage comparisons, all missing windows, and 11,880 additional partition × site/region × lead panels. Largest existing comparison arithmetic difference is 2.91e-11; largest new partition metric difference is 9.10e-13. The new partition audit uses scalar arithmetic and independently reconstructs support sets; full raw audits first validate the accepted observation arrays and common masks.

The protocol was frozen locally at 13:15:34 UTC, followed by the read-only snapshot. Source/input freeze was recorded locally at 13:23:19 UTC before local launch at 13:23:41 UTC. Compute receipt clocks are retained separately; host clocks are not assumed synchronized. The bounded systemd job succeeded in 1.150 seconds with 30.2 MB peak memory, one numerical thread, 1 CPU / 3 GiB / 0 swap limits, under the shared 8 CPU / 22 GiB / 0 swap slice.

The first local portable replay failed because its reader expected a different artifact filename. The executed source and results remain unchanged; a separately named reader uses the actual retained filename. The failed stdout/stderr, original reader, corrected reader manifest and successful replay are retained. This was a packaging error, not a numerical discrepancy.

Frozen prediction SHA-256: `ecc85b3998c408212a811301c0065efac1f691ec21ec98b63bfe0d3b35924e19`. Frozen supplemental baseline SHA-256: `f7f406362e4d92b5faf03e3d9ebf6053995707eb5192faa42a8a9c2d10a22af8`. The original station operators, initial states, pre-origin boundary rule and input availability receipts are reused by exact hash through the prior published archive; none is estimated from these new observations.

## Limits and decision

This is a retrospective arrival audit of a previously issued prospective forecast. The observations are temporally and spatially correlated, and the supplemental cohort is not the original stored-baseline cohort. The 317-hour forecast ends December 19 at 08:00 UTC, preserving the previously disclosed 19-hour shortfall from 336 hours. Issue [267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267) tracks the future coverage contract; this frozen forecast is not extended. No significance claim, 14-day skill claim or promotion follows from this prefix.

See [README.md](README.md) for the exact offline command and four-file portable download closure.
