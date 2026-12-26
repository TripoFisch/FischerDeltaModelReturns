# Selection record

The starting model was 34733bddea77cca0486ba3724f4b309af9d141ca. Commit 9558579e0697af5e6387d5b0a9110d433fab82d9 set the [rules](protocol.md) and [initial order](plan.json). Full results are in [decisions.json](evidence/decisions.json). The [manifest](experiments.json) includes unsuccessful trials. A selection in that file identifies a run to compare in detail. Only the preferred entries in the decisions file select a historical replay.

## Rotterdam

We ran 40 variants across the 29 existing windows, including a zero-width control. Only two passed all development checks. The 4 m and 8 m asymmetric limits returned pooled deep RMSE of 595.379 and 595.314 mg/L respectively against 595.449 for the control. Both limit the transition to half of each adjoining layer by area. The 8 m case won on the declared first criterion. We froze [the choice](frozen.json) and code at b442d498cdaf5afd89ceb7406616b58cf2047c7a.

Only 11 January 2018 qualified among the 40 planned starts. We committed the [extension](extension.md) at 5bdacf398a8d866c3d34705bb165b0ed81532de2 before either independent simulation. The [screen](evidence/screen.json) stopped at entry 58, 11 December 2018. No threshold, formula, gauge or date already selected changed. The dates are the start of the input records. Scoring starts after spin-up. Both new windows have 1,152 valid readings at each depth and 14 peaks.

| Input start | Deep RMSE, previous → trial in mg/L | Peak MAE in mg/L | Timing MAE in minutes |
| --- | ---: | ---: | ---: |
| 11 January 2018 | 56.41 → 55.83 | 100.97 → 100.91 | 110.7 → 106.4 |
| 11 December 2018 | 951.89 → 917.89 | 1,409.38 → 1,452.03 | 110.0 → 105.7 |

Deep RMSE improved on both. The misses were independent peak MAE, overall peak MAE and overall absolute peak bias. On 398 tides the signed peak bias went from −851.72 to −852.33 mg/L. The trial retained 76 original wins. The 2 February 2024 residual crest came 30 minutes early, compared with 20 minutes early in the previous accepted replay. It was at the inherited 30-minute limit. No second candidate was tried on the two new records.

## Benicia

We used 65 variants, including a no-change control. We screened 56 on the February flood alone. The remaining nine ran on all 19 windows. Each already missed at least one flood or pooled requirement. We left the two independent records unopened.

The opposing-flow experiment is shown in detail because it improved the main crest, earlier peak MAE and late removal while retaining 60 original wins. It did not qualify. The reduced constant dispersion experiment with the 5 m sill limit had an even lower pooled deep RMSE of 4,498 µS/cm. It missed the five-day, ebb, bias, upper-layer and early peak checks. Requiring seaward bed flow on both sides of the bridge instead reduced final-day bias to +428 µS/cm but raised ebb RMSE to 2,113 and earlier peak MAE to 5,239 µS/cm. There was no qualifying candidate to rank.

## Keansburg

We repeated four parent simulations and 32 nested runs. Nine are the original controls, nine use flooded depth moments, nine also separate wind and incoming wave energy, and five isolate effects on one grid. The primary comparison is the flooded depth calculation. None passed every test. No estimate from a figure was used in place of a missing digital measurement.
