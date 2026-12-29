# Can both width and area follow the surveyed banks through a join?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-waterline-20261229.html) · Physical flume · 2026-12-29 · completed

Following the surveyed waterline did not rescue the A11 exception.

## Question

Why does the original anchor miss width on the flat-sided rough channel even though the depth improves?

## Method

A11 was the width exception in the first join comparison. Keep the full original stock relation through the measured maximum in both alternatives. First, correct extrapolated stage from its equivalent in-section value at that maximum using the same quarter-flow decay, deriving width from geometry. Second, allow a small width correction inferred solely at that anchor to decay by one tenth, one quarter or one half of its flow while deriving area by integrating the physical width correction over the stage change. The quarter-flow correction is primary. Repeat the original held splits and original perturbations. Show any jump, mismatch between area and width, slope reversal, absent series and individual family loss. These are development comparisons.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

Correcting the anchor in depth and integrating the width residual reduced the 63-case depth error to 3.7245 mm. The simpler anchor gave 3.7296 mm.

A11 width error was 0.1953% versus 0.1781% for stock. Direct geometric width gave 0.1915%. The alternate A1 wall and grouping near duplicates also caused A1 losses.

## Physics

Integration ties incremental area to the adjusted width over stage. It does not identify the correct area and width at the empirical join.

## Prediction

The width and robustness checks remain adverse even after two alternative calculations.

## Decision

Keep stock. Do not lower the tolerance because the error is small in absolute terms.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-waterline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-waterline-20261229.json)
