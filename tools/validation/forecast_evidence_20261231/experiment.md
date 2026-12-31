# Sacramento–San Joaquin Delta, archived model comparison

## Plan

31 December 2026 UTC, before reviewing the new scores. Reuse the production contest matcher and the [complete fortnight protocol](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/43b0803e5b0e95b70f8a76fcab9ad77034dc026a/tools/validation/forecast_horizons/fortnight.md). Advance the cutoff to 31 December 00:00 UTC. The existing 30-day window runs from 1 December through the cutoff. Use only the frozen operational snapshots. The observation snapshot was taken after cutoff. Verification readings can include agency revisions.

Match successful publications of live:ours with version ours and live with version dsm2 on nominal issue, Delta physical check, target time and reading time. Require equal observations and resolve no ambiguous duplicates. Use the later publication receipt for the common clock. Keep forecast days 1 through 14 separately. For each physical series and test, select the earliest eligible publication for each nominal UTC issue date before checking for at least one verified reading in each day. Report station RMSE, its median across stations and counts of lower errors, separately by quantity. Report day 1 and day 14 explicitly. Keep comparisons to holding the last observation separate.

Additional checks examine the recorded times, common reference runs, verification offsets and source identities. Examine NOAA fields before adjustment on common prospective points within their native horizon where available. Those checks test the effect of adjustments, distinct from an independent forecast competition. No solver reruns, numerical comparisons between machines, calibration or operational changes.

## Result

The complete cohort contains 28,209 forecast–reading pairs across ten historical starts for each of 30 gauge series. Those starts predate 2.1.6. Several starts can verify against one reading. This test cannot grade a newly deployed release.

| Quantity | Day 1 Sturgeon / DSM2 | Gauges closer for Sturgeon | Day 14 Sturgeon / DSM2 | Gauges closer for Sturgeon |
| --- | --- | --- | --- | --- |
| Flow, m³/s | 27.885 / 27.904 | 3 of 5 | 58.417 / 58.430 | 5 of 5 |
| Marsh salinity, PSU | 2.627 / 2.661 | 2 of 2 | 2.965 / 2.975 | 1 of 2 |
| Conductivity, µS/cm | 45.733 / 46.490 | 8 of 23 | 129.407 / 129.118 | 7 of 23 |

Count wins at full precision. The 0.014 m³/s flow advantage on day 14 is small. These records alone cannot establish that such a margin exceeds gauge uncertainty. On the separate held-reading cohort (27,855 pairs), holding had the lower median error on day 14 for all three measures. See daily.csv and stations.csv for counts, clocks and margins.

Every complete pair shared a Delta reach time, reference run ID and successful publication time. The archived models share substantial inputs. Sturgeon starts its hydraulic window from HYDRO, warms transport on earlier HYDRO fields and uses its own hydraulics and transport in the forecast window. The input descriptions can differ. The archive cannot certify identical inputs for all modules or a comparison against an independently issued California forecast. The Delta series have no direct raw SFBOFS comparison. The common Bay reaches are outside the Delta comparison.

To reproduce, run tools/validation/forecast_horizons/score.py from revision 43b0803e5b0e95b70f8a76fcab9ad77034dc026a on frozen ledger and observation snapshots with END=1798675200, START=1796083200 and REGIONS=("sf-bay-delta",). For each complete DSM2 station row cross-check the acknowledged versions, Delta reach clock and reference run identifiers in the two ledger records. The contest pairs the same nearest gauge reading within 30 minutes. Files with subsequent gauge revisions can produce different scores. These findings support keeping the comparison visible and investigating salt error. No model promotion follows.
