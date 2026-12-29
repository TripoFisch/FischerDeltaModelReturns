# Do the early gains extend through the fall transition?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-transfer-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

Adjacent forecasts and disjoint starts gave opposing results.

## Question

Can the 2023 choice beat the earlier four disjoint forecasts and still work on later starts?

## Method

Test all launches, equal-date weighting, seven consecutive disjoint 14-day episodes and each omission in turn. Report the first four episodes against the published comparison. Separately test forecasts launched September 28 or later and their day-14 errors. Preserve the sign of poorer results and missing coverage.

## Measured

Require lower daily and day-14 root mean square error versus holding either the last reported hour or the last daily mean in each later year. Also require no daily or final-day damage versus the earlier analogue on its four matched independent starts, no daily error increase after that block or under either clock stress, and no additional misses or false alarms against repeating the last day for mean temperature and six-hour exposure above 17.5°C. Report all tests and alternatives. A pass supports further independent study only.

## Results

Daily error for the 2023 choice beat the daily hold on all starts in both later years. On seven disjoint starts the same error rose from 1.038 to 1.324°C and from 1.691 to 1.848°C.

Omitting any one disjoint window retained losses of 0.124–0.369°C in 2024 and 0.104–0.254°C in 2026. No candidate met every transfer condition.

## Physics

A few large changes can matter differently for launch dates near a change and those farther away.

## Prediction

Overlapping starts alone overstate the consistency of these gains.

## Decision

Retain both test designs and the previous behavior.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-transfer-20261229.json)
