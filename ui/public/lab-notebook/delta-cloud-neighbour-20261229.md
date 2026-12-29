# Do conflicting neighbouring sensors warn against incorrect upstream transfer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-neighbour-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A nearby sensor’s agreement is useful evidence, yet three station-period failures survive the most local check.

## Question

Two nearby gauges can disagree because of a confluence, station support or drift.

## Method

Delete one anchor analytically in the leaky water graph. Predict its discrepancy from all other earlier sensors via the free-node harmonic balance. Verify by direct omission. Compare sign and magnitude agreement, a smooth trust ratio and a one-support fallback. Never choose sites from scored readings.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Direct omissions at three index positions per issue agreed with the analytical removal to within 1 × 10⁻⁷. A shared signed discrepancy on the full network gave 418.72 µS/cm with 144 failures. The continuous agreement score gave 414.61 with 102.

Shorter influence and agreement gave 429.80 and three failures. Letting an isolated gauge stand on its own gave 428.73 but eleven failures. The former still deteriorated up to 23.6% with the measurement stresses.

## Physics

Electrical-network weights can connect stations through water from opposing times. A nearby location need not have sampled the same parcel.

## Prediction

The most restrictive method won 98 of 231 comparisons against holding and 12 of 15 against DSM2, below a useful all-site improvement.

## Decision

Keep the deletion test as a diagnostic. Reject spatial consensus as a stand-alone correction.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-neighbour-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-neighbour-20261229.json)
