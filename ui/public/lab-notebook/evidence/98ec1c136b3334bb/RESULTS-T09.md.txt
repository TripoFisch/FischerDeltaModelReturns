# T09: delayed PPT observations expand the verification cohort

The installed timer completed its actual 09:05 UTC request successfully. The forecast still has one origin, December 6 at 03:00 UTC, and the same frozen prediction and baseline bytes. No model rerun, fit, initialization or new manually triggered provider request was made. Earlier T06–T08 evidence remains unchanged.

## Exact support and revisions

T09 contains 172 accepted observations and supplemental common pairs across all eight stations. Its accepted target times span 03:15–08:45 UTC. There are 24 elapsed target times (192 station/time opportunities), 20 unavailable elapsed opportunities and 1,244 future target times. The original baseline cohort remains separate: 20 ANH pairs only.

All 39 supplemental T05 pairs and all 123 T08 pairs remain present with identical accepted values. There are no support losses or accepted-value revisions. Compared with T08, the 49 additions comprise 17 delayed observations at previously represented stations, 12 newly elapsed observations at those stations, and 20 delayed observations at newly represented PPT. PPT's accepted targets run from 03:15 through 08:00 UTC; these data were unavailable in T08. A new accepted station changes composition, not the forecasts.

Relative to fixed T05, 133 supplemental additions split into 17 already-elapsed and 96 newly elapsed targets at previous stations, plus 8 already-elapsed and 12 newly elapsed targets at PPT. Original ANH support expands from six T05 pairs to 20: two delayed and 12 newly elapsed additions. Relative to T08 its five additions comprise two delayed and three newly elapsed targets. All six predictors share one exact mask within each named baseline cohort.

## Errors and harms

The 24-hour repeat baseline has lower MAE than every physical branch overall and in both western and interior panels. Initialization raises supplemental overall MAE by 17.37 µS/cm versus free; native cadence raises it by 4.80 µS/cm. On the original ANH-only cohort the repeat baseline also wins. These few correlated hours do not demonstrate general forecast skill or a significance result.

Supplemental MAE, µS/cm (all station, western and interior supports retained):

| Support | Pairs | Free | Initialized | Native | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 172 | 332.06 | 349.44 | 336.86 | 995.00 | 228.28 | 969.92 |
| western | 64 | 630.94 | 658.91 | 643.83 | 2,215.42 | 525.16 | 2,134.19 |
| interior | 108 | 154.95 | 166.04 | 154.95 | 271.79 | 52.35 | 279.99 |
| station:OBI | 23 | 44.29 | 53.25 | 44.29 | 20.17 | 19.39 | 9.87 |
| station:MDM | 21 | 32.59 | 27.84 | 32.59 | 12.52 | 10.00 | 13.58 |
| station:PPT | 20 | 16.16 | 5.76 | 16.16 | 26.60 | 7.55 | 18.36 |
| station:PCT | 20 | 560.01 | 598.07 | 601.25 | 3,964.95 | 979.45 | 4,834.09 |
| station:CSE | 23 | 1,046.19 | 1,101.77 | 1,046.19 | 2,490.13 | 440.17 | 1,648.34 |
| station:EMM | 21 | 243.71 | 231.80 | 243.71 | 248.33 | 185.57 | 94.98 |
| station:ANH | 23 | 475.97 | 599.26 | 475.97 | 950.00 | 181.52 | 969.99 |
| station:JER | 21 | 179.09 | 105.96 | 179.09 | 297.33 | 32.00 | 335.68 |

Original stored baseline cohort, independently masked (no western coverage):

| Support | Pairs | Free | Initialized | Native | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 20 | 512.22 | 635.70 | 512.22 | 1,164.95 | 198.80 | 797.54 |
| western | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| interior | 20 | 512.22 | 635.70 | 512.22 | 1,164.95 | 198.80 | 797.54 |
| station:OBI | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:MDM | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:PPT | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:PCT | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:CSE | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:EMM | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:ANH | 20 | 512.22 | 635.70 | 512.22 | 1,164.95 | 198.80 | 797.54 |
| station:JER | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

Every one of the 198 station/group/lead panels per cohort remains in the raw score files, including empty later horizons. The 81 original and 315 supplemental positive-MAE harms are retained. These overlap across panels and are not independent events. No daily mean is eligible yet; no prospective storm rule was frozen, so storm skill remains unclassified. The forecast still ends December 19 at 08:00 UTC; its missing final 19 hours are not fabricated.

Native and free are distinct frozen arrays. They differ in 12 of the 172 currently scored supplemental cells, with maximum absolute difference 421.40 µS/cm; they are equal in all 20 original-cohort ANH cells. The complete arrays differ in 9,250 of 10,144 cells. Exact array and mask identities are retained with the plot.

## Execution and reproduction

The raw snapshot was retained at 09:05:33 UTC; the new source/input freeze was written at 09:05:41 UTC before numerical audit. The compute audit records 09:05:47 UTC on its own host clock; the local launcher receipt records its own clock separately. The prepared source archive SHA256 is `31aff7cb5db7d69053f231c918bf6ce4c01f55a2037cae0828e326d959ab0a91` and the freeze SHA256 is `73d8fe3bd9c0f2d4e4d622e3743a7174f1098aa96b1858c93bfb3c81652d3ead`.

The T09 full-capture audit and comparisons against T05 and T08 pass 42,329 scalar checks. Across T06–T09, four full-capture audits and seven comparison audits pass 159,979 checks, maximum discrepancy 2.91e-11. The compute service exited successfully under the one-CPU, 2 GiB, zero-swap, one-thread research limits: 235 ms service runtime, 209 ms CPU time and 21.9 MB reported peak memory. Exact stdout, stderr, journal, source hashes and archive receipt are retained under `evidence/t09-compute/`.

Run `python tools/validation/salinity_verification_arrivals/reproduce.py` to replay every retained scientific batch without network or writes. The separate `TIMER-READINESS.md` documents remote persistence, finite expiry and failure behavior. T10 and T11 remain predeclared and pending; T12 is excluded from this round.
