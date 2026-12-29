# Does the physics transfer across a change of shape and surface?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-transfer-20261229.html) · Physical flume · 2026-12-29 · completed

Most of the apparent gain comes from the rough floodplains.

## Question

Can one laboratory setup predict discharge and flooded area in a different setup with the same material?

## Method

Fit shared smooth roughness using the plain trapezoid A4 and A2. Use A7 to represent the standard rougher floodplain as a distinct calibration class. Fit all coefficients only on these cases, with no local fit at verification sites. Test separate widths A1 and A3, one asymmetric bench A6, vertical walls A8 and A9, and flatter side slopes A10 and A11. Identify the low-density roughness case and the questioned A5 measurements as diagnostic only. Compare nominal published bankfull control, single-section, divided and momentum-coupled predictions at fixed geometry.

## Measured

Keep all geometry families visible and require no loss above 5% relative to the matched controls at an individual family. Report residual units, same-case calibration support and every disagreement. Whole-section empirical fits requiring local data are a separate comparison.

## Results

With only A4, A2 and A7 supplying calibration, depth error on 138 other measured flows fell from 8.02 to 3.40 mm versus uncoupled banks. The rough sections fell from 17.75 to 3.51 mm.

For 112 smooth flows the same change made the error worse, from 2.48 to 3.37 mm. A6 alone rose from 3.13 to 4.30 mm.

## Physics

Large speed contrasts can justify interfacial drag. The same fitted resistances do not transfer uniformly across materials and widths.

## Prediction

The pooled reduction masks systematic losses at smooth banks.

## Decision

Test separate bank materials and explicit obstacles before any wider use.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-transfer-20261229.json)
