# Will salt follow the channel without overwhelming the fresh end?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-relative-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Scaling earlier salt errors by local concentration protects some freshwater sites but leaves large failures.

## Question

Wide corrections improve average conductivity but transfer absolute salt errors between unrelated water bodies.

## Method

At each valid anchor compute the clipped point discrepancy from the last 25 hours. Replace an absolute increment with a fraction of local initial conductivity using the product of the prelaunch signal and the lesser of one and destination divided by prior gauge concentration. Compare a bounded relative gradient to absolute propagation on both steady geometry and tidal graphs.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

On 233 complete station and launch pairs, error fell from 433.93 to 398.58 µS/cm on the geometry graph and to 401.14 on earlier water transfers. The methods won 124 and 120 of 231 holding comparisons and 13 of 15 against the better aligned DSM2 set.

Those same two methods produced 228 and 186 station windows more than 5% worse. At the shorter memory the count fell to twelve, with mean error 426.43. The extra marsh support still exceeded the limit under a measurement stress.

## Physics

Rationing the increment on the fresh side does not prevent it following the wrong branch.

## Prediction

The average improves at a high cost to individual sites.

## Decision

Reject wide relative transfer. Keep the paired directional and local alternatives.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-relative-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-relative-20261229.json)
