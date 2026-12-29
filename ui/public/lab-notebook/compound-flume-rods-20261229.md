# Does explicit obstacle pressure explain poor transfer between smooth and rough banks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-rods-20261229.html) · Physical flume · 2026-12-29 · completed

An explicit obstacle force helped rough-bank transfer, with a parameter warning.

## Question

Do emergent stems slow the bench differently from a constant fitted roughness?

## Method

Use one smooth bed coefficient for the entire section. Add a hydraulic drag force proportional to submerged rough-bench area and velocity squared, representing wetted obstacle height with depth. Fit one nonnegative effective frontal area per bed area times drag coefficient on the rough training examples. Compare zero, shared and rough-only lateral exchange. Hold coefficients fixed across the A4,A2,A7 training to the original seven transfer geometries. Test local fits separately. Keep low-density A7B outside model selection. Use the previous Wallingford splits without changing any training or support rule. They are now development diagnostics. Report section level, average velocity and width for each held family and compare both stock and fixed alternatives. No changes to the running model.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

At a common exchange coefficient the obstacle model gave 4.10 mm high-flow depth error versus 4.03 mm for a Manning contrast. It reduced the systematic split from 2.81 to 2.29 mm.

With drag weighted by flooded bench area the high-flow result improved to 2.75 mm. The effective exchange hit the upper bound and the reduced-density A7B diagnostic remained poor.

## Physics

Emergent rods impose pressure drag over submerged height. The fitted value cannot separate obstacle count, spacing, diameter and wake effects.

## Prediction

A physical-looking improvement depends on the coupling law. It fails some geometry and surface transfers.

## Decision

Do not infer a marsh vegetation coefficient from these rods. Check its stability separately.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-rods-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-rods-20261229.json)
