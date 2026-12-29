# Can a physically constrained estimate learn additional heat storage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-calibration-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

The combined 2023 choice reduced full-period daily error but lost the disjoint comparisons.

## Question

How much transferable information remains after the heat calculation?

## Method

Fit regularized linear corrections to departures on 2023 only. Compare weather, an upstream branch effect and a flow-scaled energy response separately and together. Lock coefficients and the lowest development error among changed forecasts before scoring 2024 and 2026. Report gains and losses of all alternatives including the fixed physical approach.

## Measured

Require lower daily and day-14 root mean square error versus holding either the last reported hour or the last daily mean in each later year. Also require no daily or final-day damage versus the earlier analogue on its four matched independent starts, no daily error increase after that block or under either clock stress, and no additional misses or false alarms against repeating the last day for mean temperature and six-hour exposure above 17.5°C. Report all tests and alternatives. A pass supports further independent study only.

## Results

The 2023 fit selected the full set of predictors, with a development error of 1.619°C. The later daily errors were 1.140 and 1.414°C. Its day-14 error of 1.701°C in 2026 lost to both persistence controls.

Against the held daily mean, the fitted forecast reduced six-hour false calls from 114 to 54 and 175 to 109. Misses rose from 84 to 98 and 120 to 177.

## Physics

Coefficients fitted to one year cannot identify the cause of a changing seasonal pattern.

## Prediction

The full daily gain obscured missed heat and poorer disjoint forecasts.

## Decision

Reject this calibration for forecast use.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-calibration-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-calibration-20261229.json)
