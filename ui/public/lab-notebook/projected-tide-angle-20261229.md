# Can a phase rotation preserve the strength of the two currents through a change of direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-angle-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Preserving the unweighted speed while changing phase regained four detections at the six surveys. It increased false calls by 22.

## Question

A blend applied to both velocities can shorten the vector of mean speed and vertical difference, reducing the modeled kinetic energy at a turn. Does this matter?

## Method

Resolve the two velocities into their mean and half-difference. Use the shared slack direction with the unweighted root mean square speed, then reverse these roles. Try preserving instead the linear blend of both speed norms with the original prelaunch weight. Use only the two end forecasts and their frozen blend to recover that interpolation weight. Zero-length vectors remain zero. Verify energy at every nonzero point. Keep the original weights independent of observations.

## Measured

Reproduce the prior dual-clock current error, hits and false calls, original seven-frequency estimate, earlier agreement method and all available holding controls on identical timestamps. Require a lower average two-layer velocity RMS error across issues, lower day-14 error, no issue regression above 5%, no loss of correctly oriented detections, no increase in false opposing calls or missed-turn penalties for flood or ebb against the dual-clock result in both samples. Compare opposing directions at 2 cm/s in both layers and charge missed observed turns 90 minutes. Reconstruct the layer mean to 1e−12 m/s. Keep losses. No promotions on reused dates. Also report each method against the shared slack estimate. This adjustment does not enforce a hydraulic water balance.

## Results

Keeping the shared direction and original speed raised correct detections from 277 to 281 in the reopened surveys, with 225 rather than 203 false alarms. The reverse combination found 280 and raised 264 false alarms.

Interpolating the speed magnitudes separately gave 277 correct detections with 213 false calls. It raised false calls from 509 to 535 on the earlier NOAA set and from 402 to 414 on USGS.

All three calculations matched their intended mean squared speed to within 1e−12 m²/s². None exceeded the 5% single-issue loss threshold against the unweighted pair.

## Physics

Resolving speed and direction separately changes behavior when two predicted currents point in different directions. A correct norm does not determine which layer reverses first.

## Prediction

The forecast error gains were too small to offset additional false alarms. No method restored the original detection count at the six sites.

## Decision

Reject these amplitude substitutions. Separate cross-channel circulation and vertical motion in the next study.

## Limitations

This diagnostic preserves a chosen squared speed of the measured pair. It cannot establish hydraulic energy conservation outside the instrument bins.

Use the 41 development windows and six additional surveys after the original test was recorded. These are now development data. Keep all 47 issues and the original controls, report each cohort separately. Estimate weights and scales from prior measurements or from the two forecast columns. No new inputs at verification. Use paired scores, including holding on 46 issues. No additional forecast-provider data are available.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-angle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-angle-20261229.json)
