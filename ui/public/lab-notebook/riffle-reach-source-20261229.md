# Does the hatchery thermometer anticipate the riffle's next temperature change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-source-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

Continuing a recent hatchery trend amplified the error.

## Question

Do inlet and local thermal trends offer predictive information in addition to weather?

## Method

Compare fixed source temperature, a short trend that saturates in three days, a lagged source change and a separate 2023 seasonal source curve. Use one branch energy gain and test an alternative which ignores local weather. Distinguish proxy temperature at the hatchery from a measured mainstem inlet.

## Measured

Require lower daily and day-14 root mean square error versus holding either the last reported hour or the last daily mean in each later year. Also require no daily or final-day damage versus the earlier analogue on its four matched independent starts, no daily error increase after that block or under either clock stress, and no additional misses or false alarms against repeating the last day for mean temperature and six-hour exposure above 17.5°C. Report all tests and alternatives. A pass supports further independent study only.

## Results

The combined weather and hatchery trend increased daily error to 1.639°C in 2024 and 1.829°C in 2026. The temperature-only trend reached 1.668 and 1.850°C.

Using the 2023 seasonal inlet curve improved later daily error to 0.628 and 0.973°C after September 28. The same curve missed the earlier 56-day results badly at 1.901 and 2.132°C.

## Physics

Temperature changes at the hatchery may depend on operations that a short observed trend cannot anticipate.

## Prediction

No source trend met the earlier comparison and later warning criteria.

## Decision

Check the timing of operating targets before using an inlet trend.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-source-20261229.json)
