# Does the exposed area divided by discharge control the riffle's heat response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-balance-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

The simple air-and-flow temperature response helped overall, but missed one final-day comparison and earlier episodes.

## Question

Will a response tied to measured starting flow and a visible reach improve the next two weeks?

## Method

Primary method adds the effect of the GEFS air change on the initial daily water temperature. Gain is one minus the exponential of negative atmospheric conductance times exposed area divided by water heat capacity and the sum of hatchery and barrier flows. Compare fixed and variable initial flow, smaller and larger areas and a finite storage response. Use the prior scenario sizes and preserve temperatures when forcing is constant.

## Measured

Require lower daily and day-14 root mean square error versus holding either the last reported hour or the last daily mean in each later year. Also require no daily or final-day damage versus the earlier analogue on its four matched independent starts, no daily error increase after that block or under either clock stress, and no additional misses or false alarms against repeating the last day for mean temperature and six-hour exposure above 17.5°C. Report all tests and alternatives. A pass supports further independent study only.

## Results

Daily error dropped from 1.175 to 1.155°C against holding the last daily mean in 2024 and from 1.423 to 1.389°C in 2026. Day-14 errors were 0.979 and 1.680°C. The last hourly reading reached 1.664°C in 2026.

A fixed-flow sensitivity reached 1.174 and 1.386°C daily. Adding a mixed volume reached 1.153 and 1.388°C. The 2024 historical analogue remained closer on the first 56 days.

## Physics

Exposure area and discharge control the assumed air response, but the effective area has no survey here.

## Prediction

The improvement depends on the time period and the persistence control.

## Decision

Keep an area and discharge calculation in future tests.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-balance-20261229.json)
