# Can a rectangular survey crash the production channel fit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-constant-width-20261229.html) · Physical flume · 2026-12-29 · completed

A real rectangular survey can crash the hinged fit when it tries to report width agreement.

## Question

The real Newcastle measurements triggered a division by zero during the hinged model fit. How often does the original fit break and is a narrow guarded change safe?

## Method

Run the unchanged fitted-area and width method on every original Newcastle split and preserve exceptions as unsupported. For a separate control use a study-local source copy that changes only the score of a constant target to one if recovered to numerical precision or zero otherwise. Never replace the fit selection or coefficients. Test constant width, constant area, both constant, insufficient samples, repeated flows, small nonzero spread, nearly tied hinges and units. Verify exact matching of all supported UK scores, inferred geometry and velocities. On the newly supported Newcastle cases include separate matched local physics and control comparisons. Do not edit the live implementation.

## Measured

Require no loss of support, finite diagnostics, no changed coefficients or changed velocity on cases that already work, and clear identification of fallback cases. Preserve existing minimum support and the specific failure signature. Any field fix must be a separate decision with tests.

## Results

The unchanged code raised division by zero at N3 and N5 on the high split and N3 on systematic omissions. The review patch recovered all three. In 127 synthetic checks it recovered 33 exceptions and left 19 unsupported inputs unsupported.

Geometry, velocity and coefficients were unchanged on every working synthetic case and all 30 UK fits. Constant-width diagnostic scores changed on three UK A1 checks where round-off had masked a zero variance.

## Physics

This is a scoring exception inside an otherwise fitted hydraulic shape. A perfectly constant response does not have an ordinary coefficient of determination.

## Prediction

The guard restores computation. It does not change the predictions of supported cases or demonstrate a general accuracy gain.

## Decision

Retain a tested six-line patch for review inside the experiment only. Check the Bay configurations and archived surveys separately.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-constant-width-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-constant-width-20261229.json)
