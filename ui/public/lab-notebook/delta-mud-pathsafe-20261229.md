# What if uncertainty also changes the shape of the restart correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-pathsafe-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Both three-quarter trust and a blend of travel paths with static geometry leave unacceptable local errors.

## Question

Paths identified from earlier tides barely affect Sunrise while graph diffusion is stronger there. Which choice is more tolerant of error in the two readings?

## Method

Rerun the travel and graph mixture for the same seven launch perturbations on two days of earlier transport plus the unperturbed control. Keep the 25-hour signal as registered. Separately compare fixed three-quarter trust on a seven-day average. Test full periods, directions of change by station, inventory, opposing input and verification perturbations, and both map positions. No target-dependent choices.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

Three-quarter trust in the weekly mean gives 3,358.8 µS/cm across twelve marsh starts. A mixture of a two-day travel calculation and geometry, using the most recent 25 hours of readings, gives 3,352.2. Both beat holding the launch value on five of twelve.

The three-quarter method exceeds 9% added error under the starting-data tests. It reaches 10.61% across the alternate meter series. The path blend reaches 5.65% when the starting and target errors are opposed at Sunrise on November 2.

Both improve the ordinary full-period mean to about 433.09 µS/cm and give 12 of 15 on the more closely aligned DSM2 comparison. These network results include the point inverse.

## Physics

A shorter transport history puts the effect in a different branch of the network. Halving path confidence or reducing trust uniformly does not identify a stable physical source.

## Prediction

The improvements in average error do not meet the individual-station criteria.

## Decision

Reject both as replacements. Keep their perturbation results as controls.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Registered in response to a failed perturbation, using revised historical forcing. A three-percent stress is an assumed uncertainty, not a gauge specification. Do not change the live implementation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-pathsafe-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-pathsafe-20261229.json)
