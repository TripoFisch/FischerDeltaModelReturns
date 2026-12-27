# Decisions and independent checks

The [protocol](protocol.md) was committed as de29a3d. Development used the same 23 Rotterdam and 19 Benicia windows as the previous review. The storm checks used the same event clocks, peaks, sensor probes and missing data.

## Rotterdam

All three completed development trials passed the checks on the 23 windows and retained the 76 wins against the original. The ranking used pooled deep chloride RMSE and peak MAE as the tiebreaker.

| Method | Pooled deep RMSE in mg/L | Peak MAE in mg/L |
| --- | ---: | ---: |
| spinmix200-2200 | 661.688 | 992.39 |
| spinmix150-2200 | 661.765 | 989.98 |
| spinmix200-1760 | 661.905 | 995.34 |
| Previous replay | 665.315 | 1,010.54 |

We committed [the first choice](frozen.json) and its code at e7da67e before requesting independent data. The screen used the dates in protocol order, required complete enough forcing and checked for mean deep chloride below 11,000 mg/L during spin. Scoring uses the existing 90% minimum at every depth and for the difference.

| Window start including spin | Spin chloride in mg/L | Decision |
| --- | ---: | --- |
| 11 January 2024 | 7,942 | Complete. Use. |
| 17 July 2021 | unavailable | All three marine chloride series failed the forcing check. No target downloaded. |
| 6 February 2021 | 9,292 | Only 265 of 1,152 upper and difference samples. Replace. |
| 26 January 2024 | 9,858 | Complete. Use. |

The first independent deep error moved from 143.994 to 143.993 mg/L, effectively unchanged. The second moved from 198.386 to 134.153 mg/L. The 28 new tides contributed 470 additional minutes of absolute timing error. The 287 development tides had saved 170 minutes. The combined comparison therefore missed the timing requirement by 300 minutes over 315 tides. No other trial was scored against the reserved data.

An independent rerun caught an ordering change in the thin-layer checks while adding the optional sill geometry. The first build tested the top elevation before the original lower-interface roundoff tolerance even on unrestricted faces. We restored the original order for those faces. We discarded the affected provisional runs and recomputed the two independent periods using both the original and corrected builds. All 25 control and all 25 frozen Rotterdam results matched exactly between the two builds. The trial, scoring rule, forcing, dates and choice remained locked.

## Benicia

The full trials were bottleneck-all, series-all and throat-west. No candidate passed development. The report shows bottleneck-all because it had the lowest pooled deep error. The six single-crossing sensitivities identify how an individual opening changes the error but none passes the flood requirements. The reserve windows were never opened. The 60 comparisons include the five-day subset exactly once for each of the three metrics. The subset carries no additional weight in the pooled numbers.

## Keansburg

Four parent controls and all nine wave-enabled shoreline controls matched the previous results. We ran 27 scenarios in addition to those controls. The primary comparison includes the open flanks and the stage rule, plus the pressure gradient when available for Sandy. Each scenario retained positive water at the downstream probe, zero lost or step-limited flows, Courant number below 0.683 and relative volume residual below 2 × 10⁻¹⁵. Independent checks on two further storms failed the timing or magnitude requirements. No storm case met every requirement. The published crest was scored separately from the digital records.
