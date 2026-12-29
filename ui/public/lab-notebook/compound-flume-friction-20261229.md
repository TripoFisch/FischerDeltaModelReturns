# Does a water-temperature-dependent resistance law transfer to a different flume?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-friction-20261229.html) · Physical flume · 2026-12-29 · completed

Temperature-aware resistance did not resolve steep rough-bank errors.

## Question

Can actual flume friction laws predict measured steep and mild floodplain flows without local stage fitting?

## Method

Compute smooth hydraulic resistance from the published Reynolds-dependent Darcy relation using measured water temperature. For rougher banks use printed equivalent wall roughness. Test hydraulic diameter four times radius and an alternate radius definition. Keep the source equations unchanged. Compare adding sidewalls, divided banks and the unchanged UK momentum exchange from A2,A4,A7. Use fixed viscosity and 20 °C as controls. Use Wark (1993), Appendix 4, pp. A4.15–18. The source tables and shape definitions have been inspected. No candidate score from these Australian experiments has been evaluated. Measured equilibrium depths and discharges have no forecast dates. No Australian measurement may enter a UK coefficient. Separate the mild and steep slopes, smooth and rough strips and subcritical and supercritical flow. Report absent local fits without reducing the minimum sample size.

## Measured

Require improvement in both discharge and stage across all six families with no over-5% loss to divided banks. Flag unresolved submergence or viscosity assumptions. Treat measured-temperature runs as diagnostics only. No Bay testing without adequate surveyed inputs.

## Results

Across all 85 Newcastle cases the free divided calculation missed level by 16.16 mm and discharge by 39.26%. Fitting no Australian coefficient and adding the UK exchange gave 13.68 mm and 29.80%.

A 20 °C control gave 13.19 mm. The alternate Reynolds definition gave 9.80 mm. Neither result justifies choosing an equation after viewing the observations.

## Physics

The published roughness height can exceed the depth of bench water. Some shallow trials also lie outside the assumed turbulent regime.

## Prediction

Measured temperature added no pooled advantage over the fixed-temperature control. A large residual remains in steep gravel.

## Decision

Do not use this law directly in Bay forecasts. Test cross-stream transport and partial submergence under a separate plan.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-friction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-friction-20261229.json)
