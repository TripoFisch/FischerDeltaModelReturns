# Are weekly warnings sensitive to a thermometer being 0.3°C warmer or colder?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-alarm-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

A small measurement shift reverses one of the apparent weekly probability gains.

## Question

Could a small reading error overturn an apparent benefit on weekly threshold forecasts?

## Method

Perturb the measured temperatures in both directions by 0.3°C for scoring alone. Retain all fitted paths and predictions. Compare cold and warm weekly excursions separately, retain missing days, include the previous deterministic trigger and use exactly the same pooled support across methods.

## Measured

Require the direction of any event improvement to survive both perturbations in each later year. A uniform shift is a sensitivity exercise, not a physical confidence interval for a field sensor.

## Results

On the Feather in 2024 the second-week Brier score improves from 0.027 to 0.022 using the early-error-adjusted ensemble. Moving target temperatures upward 0.3°C changes the comparison to 0.013 versus 0.029.

The Sacramento comparison in 2026 worsens from 0.081 to 0.094 at recorded temperatures but improves from 0.118 to 0.101 after a 0.3°C decrease.

## Physics

A fixed thermal boundary can turn a small measurement difference into a different event. The adjustment cannot identify actual gauge accuracy.

## Prediction

The direction of the improvement depends on unresolved temperature uncertainty.

## Decision

Reject the warning trigger and retain the separate measurement stresses.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-alarm-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-alarm-20261229.json)
