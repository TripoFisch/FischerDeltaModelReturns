# Can a partially visible bank be distinguished from the moving water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-activation-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Finer shoreline thresholds improved the lower channel but produced large errors on moderate flood days farther across the reach.

## Question

Does a spatially trained visible-water threshold improve the previous shoreline while preserving support for high flows?

## Method

Fit only on the supplied earlier Sentinel-2 near-infrared labels, withholding each earlier winter in turn. Keep each later image unopened. Use the unchanged reach control, earlier connected shoreline, mapped polygon and refitted width law as independent comparisons. Require at least three local usable training dates. Query the same height and discharge for all candidates.

First choose a monotone stage threshold per cell using the least number of label conflicts. On ties prefer the mapped shelf. Compare a solution supported only where both wet and dry records exist, a minimum cut with a half-mismatch penalty on disagreeing adjacent cells, and a zero-penalty alternative with no spatial links. Revert to the previous contact prediction outside the optically supported area. Constrain a second version of each to four-face access to the mapped canal, allowing surveyed channel cells to supply contact but not to count automatically as visible.

An independent hydraulic alternative retains connected terrain when the reported flow exceeds the earlier descriptive 100 cubic metres per second transition or the observed highest single-channel level. Also compare the earlier conditional contact method when neither support trigger is satisfied. A topology alternative imposes contact using only predicted visibly wet paths. Do not move levees or the station. Check monotonicity for the unconstrained static-stage family and exact local costs.

## Measured

Evaluate the same spatial regions, errors and controls as before. A transferable physical gate needs lower total errors and higher water overlap than static and connected terrain, no worse than width projection for either class of errors and no worse high-flow error than terrain for the primary and alternate optical rules. A useful diagnostic also beats the earlier contact method in pooled error and overlap, without claiming physical reconnection. Retain failures and test one specified primary and simpler control later even if no rule qualifies.

## Results

Leaving each earlier year out, the fine graph produced 22,259 reach errors. Directly comparing ground to water level gave 30,696 and the older contact control gave 13,816.

The graph reduced lower errors from 415 to 335. It reduced ordinary reach errors from 2,826 to 2,325 but raised moderate errors from 9,678 to 18,626.

A separate discharge switch gave 12,385 reach and 390 lower errors. It did not meet all preregistered tests.

## Physics

Nearby observations help delineate the channel, but a sparse sequence of water levels does not identify the order in which surrounding fields become wet.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the earlier connected shoreline as a control and test a correction combining fine evidence with older independent observations. Do not add a discharge switch to the model.

## Limitations

A regularized classification can cover vegetation or a dark waterway without identifying submerged width. High water and low flow may follow different clocks. The measured stage at the time of an image is not an upstream hydraulic prediction.

This analysis omits the target year during fitting but explores several possible rules on the same earlier dates. A flow threshold may coincide with a seasonal change.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:12:43.778725+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-activation-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-activation-20261230.json)
