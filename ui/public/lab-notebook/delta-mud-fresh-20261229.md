# What is left after accounting for persistent gauge scale bias?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-fresh-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A sustained calibration error changes which candidates survive. The minimum shared daily discrepancy remains within tolerance.

## Question

Two-sided perturbations that reverse the sign of calibration error between launch and verification are useful stress tests but are different from a persistent bias.

## Method

At both earlier and later measurements apply the same positive or negative three-percent shift for each of the four gauge combinations, the same timing offset at launch and verification, or the same location alternate. Include the original unbiased launch scored against the perturbed measurement. Keep the separate adversarial check and every old veto. Report range and leave-one-date and leave-one-station results without grading observations as faulty.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

The worst persistent perturbations increase one interval error by 2.50% with the weekly minimum, 5.07% with the uncertainty subtraction, 7.69% with three-quarter trust and 4.04% with the travel blend.

When the perturbation reverses sign the corresponding values are 3.03%, 4.65%, 9.08% and 5.65%. A bias that persists and one that reverses stress the model differently.

Across the sustained tests the smallest shared discrepancy still reduces average full-period relative error by at least 11.1% when dropping a launch and 3.4% when dropping a station. Across the reversed tests those margins are at least 9.5% and 2.5%.

## Physics

The same meter may be used before and after issue. Treating its earlier and later biases as independent is only one of several hypotheses.

## Prediction

The leave-out checks are stability diagnostics on two sites and six starts. No sensor bias is established.

## Decision

Retain both sustained and opposed calibration tests. Do not discard an observed error on the basis of the stress test.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Registered in response to a failed perturbation, using revised historical forcing. A three-percent stress is an assumed uncertainty, not a gauge specification. Do not change the live implementation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-fresh-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-fresh-20261229.json)
