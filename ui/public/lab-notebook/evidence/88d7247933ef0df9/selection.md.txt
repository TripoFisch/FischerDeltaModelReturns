# Decisions and independent checks

We committed the [checks](protocol.md) at f18ec76, using dd0e67b5567c7d5cc31e87ca4dc1e67f3f480e89 as the starting point. The promotion reference is the previously accepted method. Successful changes from rejected experiments do not silently enter the reference. We retained all observation masks.

## Rotterdam

We tested 30 combinations of phase, slope, head and mixing strength. The [manifest](experiments.json) distinguishes short pilots from the two full development runs. A short run cannot qualify. The eligible method with lowest pooled deep error takes precedence, with peak MAE breaking ties.

| Method | Deep RMSE (mg/L) | Peak MAE (mg/L) | Timing over January’s 28 tides (min) | Result |
| --- | ---: | ---: | ---: | --- |
| Control | 639.904 | 962.27 | 96.79 | Reference |
| rise-50 | 635.890 | 942.07 | 97.14 | Ten extra minutes of absolute error in total |
| ebb-50 | 635.947 | 941.68 | 93.57 | Eligible |

The 25 windows include all 315 known tides. The selected trial retains all 76 original comparisons, reduces the vertical RMSE from 429.751 to 429.638 mg/L and preserves the original 237 tides. The [frozen choice](frozen.json), scoring code and model were committed as 4360cb3 before downloading the independent data.

| Start including spin | Mean deep chloride during spin (mg/L) | Action |
| --- | ---: | --- |
| 5 December 2023 | 12,030 | Above cutoff |
| 14 January 2022 | 13,091 | Above cutoff |
| 17 March 2023 | 13,567 | Above cutoff |
| 20 February 2025 | — | Overlap |
| 1 February 2022 | 10,602 | Retain |
| 15 March 2024 | 11,202 | Above cutoff |
| 20 December 2024 | 10,343 | Retain |

Both retained periods have 1,152 paired samples for every measure. Deep RMSE fell from 219.96 to 206.88 and from 238.21 to 202.15 mg/L respectively. Vertical RMSE went from 85.75 to 121.58 and from 146.52 to 133.44 mg/L. The combined vertical increase of 0.0608 mg/L is small but fails the fixed limit. We retained every tide, including the two excursions in the earlier period. No other method was considered for selection after opening these records.

The additional thin-layer calculation addresses the instability suggested by the measured profiles. It is archived as a separate development diagnostic. It runs only on the old periods and has no role in the selection or promotion calculation. It increased the 315-tide peak MAE from 942 to 1,073 mg/L. A future trial needs to preserve the upper and lower water masses as the interface moves. Simply exchanging more salt through an almost empty layer weakens the bottom signal.

## Benicia

All 17 alternatives were tested on the February 2024 flood. Four were run on all 19 periods. The report shows the lowest pooled deep RMSE among the complete trials. Only the reference and this trial were repeated in the second directory.

| Method | Deep RMSE (µS/cm) | Last six hours (µS/cm) | Five days (µS/cm) |
| --- | ---: | ---: | ---: |
| Control | 7,320 | 3,098 | 1,670 |
| jet-100 | 4,470 | 2,220 | 2,149 |
| jet-30 | 4,855 | 2,610 | 2,176 |
| open.jet-100 | 5,294 | 4,187 | 1,760 |
| east.jet-100 | 5,422 | 3,623 | 1,798 |

The five-day subset includes 171 ebb and 309 flood samples. It contributes no additional weight to the pooled score. The strongest overall option retained 60 wins against the original, reached its maximum one 15-minute step early, and cut the six-hour error by 28%. The full day, five-day, ebb and flood checks failed. We did not open July 2023 or November 2024. A better description of the earlier salt supply through the western crossings is needed before assuming that a stronger eastern exchange will solve the whole problem.

## Keansburg

We reproduced the four original outer grids and nine shoreline runs. The main comparison uses the same shoreline model with the modified offshore boundary. We also ran pressure alone, wind alone and steady setup on the coarser Sandy grid. All 12 new local cases kept relative volume residuals under 3 × 10⁻¹⁵, Courant numbers under 0.683, positive water at the gauge and zero lost or limited flows.

The two smaller storms had higher paired errors on both local grids. All five Sandy runs improved that metric but left Keansburg more than 32 cm low. On the finer outer grid, four of the five temporary sites with a supported crest improved on paired RMSE. None changed the six-minute interval of the modeled maximum. The USGS temporary record at the New Jersey site is too intermittent for a timing determination from sustained levels. Its raw peak remains in the separate comparison of high-water marks.

The stations with early and late crests need different corrections. A priority for future work is spatial propagation around Staten Island and the inlet, with local bathymetry and time-resolved data at both ends. Forcing a common clock shift would leave the relative timing problem unresolved.
