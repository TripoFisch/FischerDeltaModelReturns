# Does the Turner flow disagreement coincide with larger temperature errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-thermal-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Most Turner water temperature error reflected differences lasting a day or longer. Quarters with opposing flow signs did not consistently have larger short-term temperature errors.

## Question

How much of the October water temperature error coincides with the rising pulse and discordant currents?

## Method

Compare unaltered solver and prior station estimates to paired thermometers. Separate each consecutive 25-hour block's mean error from shorter fluctuations. Require 75 valid quarters. Within a block compare signs only when at least eight readings fell into each class.

## Measured

Use seven approved starts, Turner current and the existing temperature controls. October 18 had 1,328 Turner pairs at quarter hours. The rising comparison had 275. Old River lacked October temperature support.

## Results

The 25-hour mean term accounted for 95.79 to 99.54 percent of eligible Turner squared error across starts. It contributed 99.54 percent in the October 18 period. Only one of five comparable rising blocks had larger short-term error when currents opposed.

On the rise, direct solver RMS error was 1.230°C, compared with 0.322°C for the prior station estimate. Even substituting later measured changes in Vernalis temperature increased solver error to 1.249°C. That last test cannot be used for prediction.

## Physics

Wrong-way transport could cause transient thermal errors. A persistent background difference can instead dominate the absolute temperature error.

## Prediction

The evidence does not support expecting a local current correction alone to eliminate the background temperature error.

## Decision

Keep the separate temperature and hydraulic diagnoses. Prioritize the thermal state entering this reach while checking the mouth geometry.

## Limitations

The model selects pulse times. The residual comparison does not show that current errors are harmless or identify a cause of the slow error. Measurements in the same tide are correlated.

## Reproduction

Run review_gauge.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · The slower temperature difference dominated every period. No thermal setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-thermal-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-thermal-20261230.json)
