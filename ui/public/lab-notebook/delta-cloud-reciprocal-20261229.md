# Would a backward movie find reservoirs missed by forward particles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-reciprocal-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Tracing earlier water backwards gave a similarly small mean improvement and did not rescue fast replacement.

## Question

Transport from a sensor can be the reverse of the flow needed to explain its earlier readings.

## Method

Trace the prelaunch water maps backward using transposed mass flux normalized by the donor volume. Compare forward transport with the resulting initial attribution, its forecast to the issue, and their overlap. Validate uniform markers, external sources and pure zero correction before scoring.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

For rapid replacement the reversed attribution, its blend with forward motion and shared coverage gave 75, 77 and 54 station-window failures, respectively. Repeating the water path with a volume-limited seam left 82.

With a half-tide response, returning an earlier estimate to launch time gave 432.97 µS/cm and 97 wins against holding. Averaging forward and reversed estimates gave 432.93 and 98 wins. Neither failed the nominal 5% limit.

Both slow estimates had 12 wins across the 15 better-aligned DSM2 pairs. Their wider comparison was 15 of 21.

## Physics

The adjoint assigns earlier water by donor volume. A parcel history run in reverse does not by itself estimate a missing external inflow.

## Prediction

The approximately one-unit regional effect is too small to support reversing the transport operator at forecast time.

## Decision

Keep attribution for diagnostics and subject slow moving corrections to gauge stress.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-reciprocal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-reciprocal-20261229.json)
