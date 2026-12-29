# Could a different slope or a few nearly repeated flows change the result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-forcing-20261229.html) · Physical flume · 2026-12-29 · completed

The large-flow advantage survives global shifts. Its local margin is less secure.

## Question

Which apparent gains survive the two published slopes, neighboring stage uncertainty and different ways of treating near duplicates?

## Method

Repeat held high-flow comparisons with 0.001021 and 0.001029 bed slopes, perturb measured stage by ±0.5 and ±1 mm and discharge by ±1% and ±3%. Group flows rounded to 0.01 cubic metres per second to test support near duplicates. Compare the directly observed slope as a diagnostic only. Exclude roughened families or wide A1 geometry separately. Keep the source-flagged cases separate.

## Measured

Require lower error for measured and physically derived quantities across sensitivities. The perturbations are scenarios, not certified error bars. A later measured slope may never become a forecast input.

## Results

Across twelve slope, wall, grouping, depth and meter scenarios the coupled error ranged from 3.31 to 4.85 mm. The stock result stayed above 13 mm.

The directly measured water gradient gave 4.36 mm, compared with the primary nominal-slope 4.03 mm. This is a retrospective diagnostic only.

## Physics

A common depth shift affects the estimated wetted boundary and the calibration together. It does not represent independent instrument errors.

## Prediction

Overall error is lower under the documented scenarios. A1 remains sensitive to how the outer wall and nearly repeated measurements are represented.

## Decision

Keep the paired uncertainty checks and the nominal bed slope. Do not use the measured verification gradient to drive forecasts.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-forcing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-forcing-20261229.json)
