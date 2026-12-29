# Allowing several release temperatures improved five autumns

**On day 14, averaging 27 plausible operating choices beat holding yesterday's mean at the hatchery and Robinson Riffle in each autumn tested.** Warmer spring objectives were a different matter. Directly imposing warming was unreliable, even when the projected increase was limited by measured riffle temperature.

The tests explore [documented objectives](design.md). Actual operations are unknown. No projected weather change was used. Earlier studies had already examined some or all of the gauge measurements. We had no independent issued water temperature forecast for the same dates.

## Against measured temperatures

Each pair shows day-14 root mean square error in °C for the daily hold followed by the average of the 27 scenarios. Each autumn has 96 overlapping launches. Missing data can reduce the usable count. The [method](methods.md) leaves the held values in place when branch data are missing. The lower-river result gives equal weight to FTA, FOW and Gridley.

| Autumn starts | Hatchery | Robinson Riffle | Lower three |
| --- | ---: | ---: | ---: |
| [2021](test-2021-fall.json) | 0.730 → 0.709 | 1.119 → 1.097 | 1.611 → 1.604 |
| [2022](test-2022-fall.json) | 1.073 → 0.894 | 1.089 → 1.031 | 1.674 → 1.662 |
| [2023](test-2023-fall.json) | 2.148 → 1.625 | 1.756 → 1.369 | 1.703 → 1.525 |
| [2024](test-2024-fall.json) | 1.122 → 0.770 | 1.031 → 0.921 | 1.332 → 1.224 |
| [2026](test-2026-fall.json) | 1.431 → 1.093 | 1.696 → 1.510 | 1.428 → 1.259 |

The upper channel had usable flows on only 66 of 96 starts in 2021. The simpler calendar change also gave less day-14 error at the riffle in 2021. All observations below the one-million-acre-foot storage reference occurred in that year, so the effect of low storage cannot be separated from other differences between years.

## Why keep it experimental?

The riffle had 27 warm dates in 2022. Counting each forecast separately, the ensemble mean increased six-hour misses from 34 to 70 and reduced false warnings from 139 to 56. Taking any scenario as a warning still missed 45. Warm means above the threshold and hours above it are different observations.

The same 27 alternatives increased spring day-14 error at the riffle in [2024](test-2024-spring.json) from 0.861 to 1.402°C and in [2026](test-2026-spring.json) from 1.281 to 1.553°C. They reduced error in [2023](test-2023-spring.json) from 1.803 to 0.860°C. Do not replace the current forecast.

## Verification

The final acquisition check initially compared entire nested inventories after adding 40 records. The original files are intact. [A separate check](qt_check.py) validates the original inputs and each new file against the earlier receipt. Run it with `python -B -W error qt_check.py` alongside the [offline replay](reproduce.md).
