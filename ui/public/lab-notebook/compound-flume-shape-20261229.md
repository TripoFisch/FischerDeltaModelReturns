# How well does Sturgeon recover cross-section shape from real flume measurements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-shape-20261229.html) · Physical flume · 2026-12-29 · completed

Extrapolation is much harder than interpolation at a real floodplain.

## Question

Does a fitted power law carry to a larger measured discharge in a compound channel?

## Method

Derive area, top width and section-average velocity from each measured depth and discharge using the published bench geometry. Apply the actual channel.fit and river routing build code to withheld discharges with no fit criteria changes. Check consistency of the returned velocity, area and water volume. Test a single power law and the wide_channel fallback calibrated at the printed bankfull flow separately. Use Wark (1993), University of Glasgow, Appendix 3. Separate rough and smooth surfaces. For repeated measurements at the same flow, give a discharge group one role and never train on a held point. Primary high-flow extrapolation fits the lower 70% of distinct sorted discharges, minimum eight retained for the existing model, and verifies strictly above this range. A second interpolation removes every fourth sorted distinct discharge group. Report any empty test or unavailable fit rather than relaxing minimum counts. Use stage comparisons through the same geometric area inversion. The Sturgeon hydraulic depth is area divided by top width and must not be mistaken for the deepest stage.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

On 63 larger discharges the stock Sturgeon area fit gave 13.79 mm equivalent depth error. A single power law gave 33.87 mm and the wide main-channel fallback 71.77 mm.

On the systematic 48-point split Sturgeon gave 2.47 mm. Forty-two points are in range and six are above the largest remaining measurement.

## Physics

With known discharge the current solver conserves flow on the uniform channel. Applying a main-channel width across the banks badly distorts area and speed.

## Prediction

The hinged fit outperforms the single power law overall. Neither control represents the surveyed floodplain explicitly.

## Decision

Retain the empirical control and evaluate physical extrapolation separately.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-shape-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-shape-20261229.json)
