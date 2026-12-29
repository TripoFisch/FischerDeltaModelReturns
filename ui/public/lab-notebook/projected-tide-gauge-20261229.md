# Is the apparent reversal gain robust to the choice of a detectable opposing speed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-gauge-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The extra opposing detections persisted on neighboring observations. At a stricter speed cutoff the false-call advantage disappeared.

## Question

A small change in sensor tolerance or bin placement could change counts at turns. Does the ranking depend on the 2 cm/s threshold?

## Method

Rescore the dual clock, fixed seven-constituent and agreement controls, both slack blends and changes of mean or shear separately at 1, 2 and 4 cm/s. For each threshold count readings with an observed opposing reading of the same orientation on an adjacent scheduled sample as a separate check. Report the isolated observations rather than deleting them, and the number of correctly oriented calls on sustained opposing readings. Inspect station counts separately.

## Measured

Reproduce the prior dual-clock current error, hits and false calls, original seven-frequency estimate, earlier agreement method and all available holding controls on identical timestamps. Require a lower average two-layer velocity RMS error across issues, lower day-14 error, no issue regression above 5%, no loss of correctly oriented detections, no increase in false opposing calls or missed-turn penalties for flood or ebb against the dual-clock result in both samples. Compare opposing directions at 2 cm/s in both layers and charge missed observed turns 90 minutes. Reconstruct the layer mean to 1e−12 m/s. Keep losses. No promotions on reused dates.

## Results

At 2 cm/s, 175 of 1,425 NOAA and 433 of 1,199 USGS opposing readings lacked a same-direction neighbor exactly one sample away. The shared blend correctly identified 557 of the remaining 1,250 NOAA readings versus 496 for the unweighted pair, and 240 of 766 versus 198 for USGS.

At 1 cm/s, oriented detections rose from 638 to 722 and 370 to 421, with 70 and 22 fewer false calls. At 4 cm/s, detections rose from 343 to 384 and 132 to 174, while false calls rose from 328 to 340 and 210 to 273.

## Physics

The change is visible across several thresholds and on adjacent samples. Fast opposing currents are less reliably distinguished from ordinary reversals.

## Prediction

The 2 cm/s development result cannot be generalized to every useful current threshold.

## Decision

Retain all observations and keep the threshold comparison alongside the main result.

## Limitations

A neighboring six-minute NOAA reading differs from a neighboring 15-minute USGS reading. Isolated events and small velocities do not establish a sensor fault. Neither threshold is an instrument uncertainty bound.

Use the same 14 primary NOAA and 27 USGS issues from the previous two-clock tests. Each has 28 days of earlier measurements and 14 forecast days. Use the original coverage rules and time offsets including the USGS held-out months and overlapping history exclusions. No observed target velocity enters any forecast. All these records are development data. Observation timing may differ from actual availability. No simultaneous third-party two-layer forecast is available on this support.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-gauge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-gauge-20261229.json)
