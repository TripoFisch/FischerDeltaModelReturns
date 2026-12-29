# Can the empirical curve and divided floodplain model meet without a jump?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-join-20261229.html) · Physical flume · 2026-12-29 · completed

A continuous handoff protected in-range estimates but lost on one width check.

## Question

Does using physical extrapolation only above the largest measured flow retain interpolation skill?

## Method

Preserve stock area and width through the highest training discharge. Compare raw switching, an area and width correction at that discharge decaying with relative additional flow, and a gradual convex transition. Primary is the anchor correction with a decay scale of one quarter of training maximum. Alternatives use one tenth and one half. Test continuous and monotone area, width and slope limits across and above the switch. A discontinuous answer is diagnostic. Use the previous Wallingford splits without changing any training or support rule. They are now development diagnostics. Report section level, average velocity and width for each held family and compare both stock and fixed alternatives. No changes to the running model.

## Measured

Use matched discharge and measured section. Report inferred stage RMSE in millimetres and normalized section area, top width and mean velocity errors. Require physically admissible states, smaller overall stage and velocity error against the unmodified Sturgeon fit on eligible held observations, no geometric family losing more than 5% and robustness to geometry, slope and reported instrument precision. Report unsupported fits and losses. A bench test alone cannot establish a Bay forecast improvement.

## Results

On larger flows the primary correction at a quarter of the largest measured flow reduced depth error from 13.79 to 3.73 mm and average speed error from 7.04% to 2.49%.

All 42 genuine interpolations stayed unchanged. The six remaining systematic omissions were above their training range. A11 width still lost by more than 5% relative to stock, despite the small absolute discrepancy.

## Physics

The anchored correction removes the raw step in area and width. Its slope is not guaranteed to remain continuous and its width may disagree with the physical waterline.

## Prediction

A systematic split pooled score improved from 2.47 to 2.35 mm. That is not independent evidence of better interpolation.

## Decision

Keep the join as an extrapolation candidate and test the surveyed width directly.

## Limitations

Sturgeon 2.1.3 physical-model exercise. The experimental data must be measured in a laboratory. A separate numerical simulation cannot substitute for measurements. Keep unit conversions, equipment, coordinates, case definitions and calibration support explicit. The archive date is distinct from the original laboratory experiment. No field forecast, fish score or live code changes.

Retrospective physical-model study. No production change. A measured discharge supplied to reconstruct water depth is not an issued forecast.

## Reproduction

Use an isolated workspace and restore the original document and archived inputs. Follow the offline instructions, then run python -B verify_flume.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/compound-flume-join-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/compound-flume-join-20261229.json)
