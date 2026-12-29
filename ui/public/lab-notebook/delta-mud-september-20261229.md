# Can we replay a seventh, nonoverlapping Bay verification interval correctly?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-september-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The seventh launch can be replayed exactly under its original water clock and independently under the current integration rule.

## Question

A public test in the gap between September 3 and October 3 already reports checksums for historical water and initial salt. Can it be reconstructed with the original channel solver?

## Method

Use the published September 18, 2026 08 UTC case from the independent-hour test, seven days of warmup and 336 hours of historical forcing. Require original water hashes and free origin state. Compare the uncorrected trajectories with the archived eight held sites, checking support before any new experiment. Rehearse the guarded start and point-inverse control against an existing date with identical water and telemetry.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The first attempt disagreed on channel and opening flows and the warm salt state. Volumes, external rates and basin terms matched. Reconstructing endpoint flow on the single divided step reproduced every archived water field, the initial state and 10,752 subsequent readings at eight sites.

On September 3, the unchanged, point-only and weekly candidates reproduce all ordinary and western traces exactly. The new issue has 34 eligible prior gauges out of 35, eight unused gauges and four alternate positions for the two additional marsh instruments.

All 23 September 18 integrations passed finite, nonnegative and inventory checks. The largest relative transport residual was below 9.2 × 10⁻⁹. Forty-two ordinary stations qualify over the whole period, 41 on the last day.

## Physics

The solver revision changes how it integrates the flow supplied to salt transport on a split hydraulic step.

## Prediction

Reproducing a historical run establishes a common control. The additional interval has some published model history.

## Decision

Retain the revised water for all paired tests and document the failed first attempt and exact recovery.

## Limitations

The test uses one additional historical launch. Scores are station RMS errors in µS/cm. Future external conditions are reconstructed. There is no prospective forecast, unobserved year or direct DSM2 QUAL match on this date.

The September 18 verification interval is separate from the original six scored intervals. Published earlier model results exist. Its initialization overlaps the September 3 verification period. This tests transfer to a different launch. It is neither a prospective test nor a new independent validation year. All other holdouts remain closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-september-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-september-20261229.json)
