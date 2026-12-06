# T10: more observations, with the forecast unchanged

The installed timer completed its actual 10:05 UTC request successfully. Forecast origin remains December 6, 03:00 UTC. Predictions, both separately named pre-origin baseline captures, QA and station operators are unchanged. No manually triggered observation request, model rerun, fit or initialization was made. Earlier T06 through T09 artifacts remain immutable.

## Support and revisions

T10 has 197 accepted observations and supplemental common pairs across all eight stations: 74 western and 123 interior pairs. Accepted target times span 03:15 to 09:45 UTC. There are 28 elapsed target times (224 station/time opportunities), 27 unavailable elapsed opportunities and 1,240 future target times. The original baseline cohort has 23 ANH pairs only, with accepted targets ending at 09:30 UTC.

All 172 supplemental T09 pairs and all 39 fixed T05 pairs remain present with identical accepted observations. There are no accepted-value revisions or losses. The 25 additions since T09 comprise 16 delayed and nine newly elapsed readings, all at previously represented stations. PPT remains at 20 pairs, ending at 08:00 UTC; it has no newly accepted support in this capture. Original ANH adds three pairs since T09: one delayed and two newly elapsed, retaining all 20 prior pairs unchanged.

Relative to fixed T05, 158 supplemental additions comprise 17 already-elapsed and 121 newly elapsed targets at previously represented stations, plus eight already-elapsed and 12 newly elapsed PPT targets. The separate original cohort retains its six initial pairs and adds 17: two delayed and 15 newly elapsed. Each cohort uses one exact mask shared by all six predictors; cohorts are never pooled.

## Errors and all retained harms

The 24-hour repeat baseline has lower MAE than all three physical branches overall and within both western and interior panels. Relative to free, initialization raises supplemental MAE by 20.47 µS/cm and native cadence raises it by 24.22 µS/cm. The separate original ANH cohort also favors repeat. These are changing-support diagnostics from a few correlated hours, not a forecast improvement, significance result or general skill claim.

Supplemental MAE, µS/cm:

| Support | Pairs | Free | Initialized | Native | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 197 | 356.90 | 377.37 | 381.13 | 927.19 | 229.07 | 889.85 |
| western | 74 | 651.54 | 678.48 | 716.02 | 2,025.88 | 522.96 | 1,911.99 |
| interior | 123 | 179.64 | 196.22 | 179.64 | 266.20 | 52.26 | 274.91 |
| station:OBI | 27 | 44.72 | 54.61 | 44.72 | 20.00 | 18.59 | 9.35 |
| station:MDM | 25 | 32.51 | 28.04 | 32.51 | 11.84 | 10.68 | 13.66 |
| station:PPT | 20 | 16.16 | 5.76 | 16.16 | 26.60 | 7.55 | 18.36 |
| station:PCT | 24 | 508.63 | 528.08 | 707.47 | 3,408.42 | 947.58 | 4,122.96 |
| station:CSE | 25 | 1,136.71 | 1,200.99 | 1,136.71 | 2,451.88 | 462.00 | 1,609.17 |
| station:EMM | 25 | 303.55 | 300.36 | 303.55 | 272.64 | 176.28 | 92.28 |
| station:ANH | 26 | 604.57 | 729.40 | 604.57 | 921.04 | 180.15 | 941.03 |
| station:JER | 25 | 161.37 | 115.19 | 161.37 | 297.08 | 32.96 | 335.43 |

Original stored baseline cohort, separately masked:

| Support | Pairs | Free | Initialized | Native | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 23 | 652.87 | 778.06 | 652.87 | 1,134.83 | 195.00 | 767.42 |
| western | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| interior | 23 | 652.87 | 778.06 | 652.87 | 1,134.83 | 195.00 | 767.42 |
| station:OBI | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:MDM | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:PPT | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:PCT | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:CSE | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:EMM | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:ANH | 23 | 652.87 | 778.06 | 652.87 | 1,134.83 | 195.00 | 767.42 |
| station:JER | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

All 198 station/group/lead panels per cohort and every positive-MAE harm remain in the score files: 90 original-cohort and 321 supplemental-cohort harms. These overlap and are not independent events. Only the predefined day 1 and days 1–3 lead groups have observations; day 2 onward and longer lead groups remain empty. No daily mean is eligible, and no prospective storm rule was frozen, so storm skill remains unclassified.

Native and free are distinct frozen arrays: 18 of the 197 currently scored supplemental cells differ, with a maximum difference of 1,466.91 µS/cm. They are equal in all 23 original ANH cells. Their full arrays still differ in 9,250 of 10,144 cells. Exact byte, array and common-mask identities accompany the plot.

The forecast still ends December 19 at 08:00 UTC, 19 hours short of the requested 14 days. The historical carrier-clock witness is retained separately. No future targets, forcings or predictions have been extended to address that operational coverage issue.

## Execution and reproduction

The actual response was retained at 10:05:51–52 UTC and the exact source/input freeze at 10:05:54 UTC, before the independent audit. The compute audit records 10:06:05–06 UTC on its own host clock; the local launcher clock is retained separately. Source archive SHA256: `67c1d749aa7876764dd4a25212b8dcc99eb7b293e639fd9894672eac57e98c7d`. Freeze SHA256: `ae01fcc2abbcb9902672b43703cfbc54e23f1d9cf258e8b835884dc92fbc9e21`.

The T10 full-capture audit and comparisons against T05 and T09 pass 42,741 scalar checks. Across T06 through T10, five full-capture audits and nine comparison audits pass 202,720 checks, maximum discrepancy 2.91e-11. The successful compute service used one CPU, 2 GiB, zero swap and one numerical thread: 326 ms reported runtime, 303 ms CPU time and 21.7 MB peak memory. Exact streams and journal are retained under `evidence/t10-compute/`.

Run `python tools/validation/salinity_verification_arrivals/reproduce.py` for offline read-only replay. The notebook's complete reproduction bundle includes the frozen prerequisites. T06, T07, T08, T09 and T10 all completed; T11 remains predeclared and pending. T12 is excluded from this round. The historical 08:50 timer-readiness inspection is preserved; a fresh final inspection is planned after T11.
