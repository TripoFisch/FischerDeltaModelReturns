# Do separate floodplain and main-channel conveyances improve overbank geometry?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-subsections-20261229.html) · Physical flume · 2026-12-29 · completed

Separate banks help at high flow, but their wetted edges matter.

## Question

Does water moving slowly on a bench require a different calculation from water in the center?

## Method

Test the entire section as one Manning channel, then combine a main channel and two overbank portions using their separate wetted areas and physical perimeters. Compare zero interface perimeter with accounting for the full interface. Include the one-sided bench and the plain trapezoid. Fit effective resistance using training points only. Use the common bed slope, never the measured verification slope in a prediction. Use Wark (1993), University of Glasgow, Appendix 3. Separate rough and smooth surfaces. For repeated measurements at the same flow, give a discharge group one role and never train on a held point. Primary high-flow extrapolation fits the lower 70% of distinct sorted discharges, minimum eight retained for the existing model, and verifies strictly above this range. A second interpolation removes every fourth sorted distinct discharge group. Report any empty test or unavailable fit rather than relaxing minimum counts. Use stage comparisons through the same geometric area inversion. The Sturgeon hydraulic depth is area divided by top width and must not be mistaken for the deepest stage.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

The larger-flow equivalent depth errors were 28.29 mm for a single Manning section, 11.75 mm for divided conveyance and 11.16 mm when the interface acts like a wall.

On the systematic split even the wall sensitivity missed by 6.20 mm, versus 2.47 mm for the current fit.

## Physics

A flooded bench changes resistance. Treating the interface as a solid wall imposes an artificial force.

## Prediction

The divided calculation also increased high-flow mean speed error from 7.04% to 8.61% despite the better overall stage.

## Decision

Do not replace the fitted relation with an uncoupled split.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-subsections-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-subsections-20261229.json)
