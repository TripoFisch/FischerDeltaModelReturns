# Can lateral momentum transfer resolve the floodplain velocity contrast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-exchange-20261229.html) · Physical flume · 2026-12-29 · completed

Equal and opposite drag cut the high-flow depth error by about 71%.

## Question

Does a conservative exchange between the core and the slower side flows improve prediction beyond a divided channel?

## Method

Solve a uniform-flow momentum balance with interfacial drag proportional to the submerged interface height times the signed squared velocity difference. Apply the same exchange with opposite signs. Fit a single exchange coefficient on low-flow training points and test fixed values spanning zero, 0.003, 0.01, 0.03 and 0.1. Preserve nonnegative flow, total driving force and the zero-exchange limit. Compare fitted and fixed alternatives. Use Wark (1993), University of Glasgow, Appendix 3. Separate rough and smooth surfaces. For repeated measurements at the same flow, give a discharge group one role and never train on a held point. Primary high-flow extrapolation fits the lower 70% of distinct sorted discharges, minimum eight retained for the existing model, and verifies strictly above this range. A second interpolation removes every fourth sorted distinct discharge group. Report any empty test or unavailable fit rather than relaxing minimum counts. Use stage comparisons through the same geometric area inversion. The Sturgeon hydraulic depth is area divided by top width and must not be mistaken for the deepest stage.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

Across 63 high flows the fitted exchange coefficient of 0.01265 reduced depth error from 13.79 to 4.03 mm and mean speed error from 7.04% to 2.76%. Fixed coefficients 0.01 and 0.03 gave 5.30 and 5.20 mm.

On 48 systematic omissions depth error rose from 2.47 to 2.81 mm. The wide A1 section also lost on the high split.

## Physics

The side flows and the core share momentum while preserving the section's total driving force. The observations do not directly measure the resulting partition.

## Prediction

Gains concentrate in extrapolation. The same treatment harms interpolation and some smooth sections.

## Decision

Carry the mechanism into an explicit join experiment. Keep the current model unchanged.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-exchange-20261229.json)
