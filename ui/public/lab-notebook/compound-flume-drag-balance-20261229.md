# Does the velocity gap need a nonlinear friction correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-drag-balance-20261229.html) · Physical flume · 2026-12-29 · completed

Solving bed resistance and momentum together closed the force balance. The discharge error stayed large.

## Question

If lateral drag slows one side and accelerates the other, do the updated Reynolds numbers change the measured result?

## Method

Recompute the free velocity on each side for the remaining driving force after exchanging momentum. Solve for signed interface force within the bound set by available force. Test against the simpler single evaluation of bed resistance, no mixing and a logarithmic friction-ratio sensitivity. Use exact zero and equal-velocity controls. Report any laminar or unsubmerged failure when the hydraulic law is inapplicable. Use Wark (1993), Appendix 4, pp. A4.15–18. The source tables and shape definitions have been inspected. No candidate score from these Australian experiments has been evaluated. Measured equilibrium depths and discharges have no forecast dates. No Australian measurement may enter a UK coefficient. Separate the mild and steep slopes, smooth and rough strips and subcritical and supercritical flow. Report absent local fits without reducing the minimum sample size.

## Measured

Keep all measured flow and stage errors and equation residuals. Require lower stage and directly measured discharge error than frozen resistance across both slopes and both surface types with no individual family losing over 5%.

## Results

The exact update reduced depth error from 13.68 to 13.46 mm and discharge error from 29.80% to 29.04% across 85 measurements. A single logarithmic update gave 13.45 mm and 29.01%.

The maximum exact residual at measured depth was below 5.3 × 10⁻¹⁵ m³/s². N6 still overpredicted discharge by 60.8% on average.

## Physics

The force solve respects available momentum. Its precise balance cannot compensate for missing effects of shallow gravel and uneven profiles.

## Prediction

The exact solver provides little incremental gain over one update. Neither resolves the steep flume failure.

## Decision

Keep the equilibrium check as a research control. Do not add the more expensive iteration to the model.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-drag-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-drag-balance-20261229.json)
