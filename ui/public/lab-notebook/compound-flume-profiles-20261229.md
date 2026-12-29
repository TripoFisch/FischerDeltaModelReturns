# Does the same calculation work in an independent scale model of a real river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-profiles-20261229.html) · Physical flume · 2026-12-29 · completed

Opposite results at the two scale-model sections rule out a universal treatment.

## Question

Can section physics transfer from the straight Wallingford flume to physical models of the River Main in Northern Ireland?

## Method

Use Wark Appendix 4 symmetric A and asymmetric F physical-model measurements. Parse surveyed geometry and source roughness without using these outcomes for fitting. Test unchanged wide_channel with a known main width and roughness, one Manning section, divided portions and the Wallingford exchange coefficient. Keep any calibration on the local measured curves separate. Preserve the distinction between model and full river scale and compare like quantities.

## Measured

Require independent improvement at both model sections, no tuning on their measured outcomes, explicit stage and area residuals, stable velocity and mass conservation. Do not infer live-river performance or convert to prototype scale without validating the scaling assumptions.

## Results

At 20 measured flows in physical models of the River Main, divided depth error fell from 2.49 to 2.37 mm and mean speed error from 5.88% to 5.19%.

Depth improved from 2.73 to 2.32 mm at the symmetric section but worsened from 2.08 to 2.44 mm on the one-sided bench.

## Physics

The surveyed sections differ in both bank geometry and relative flow width. Scale-model precision does not establish prototype precision.

## Prediction

The unchanged UK coupling fails to improve both sections.

## Decision

Reject blanket use at asymmetric banks. Keep those measurements as a separate development challenge.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-profiles-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-profiles-20261229.json)
