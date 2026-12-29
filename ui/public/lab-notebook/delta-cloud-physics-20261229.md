# Can a new initial condition reconcile tide paths and unknown salt supplies without adding salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-physics-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Balancing total salt by an equal concentration offset over supported cells is unstable at the fresh end.

## Question

Adding too much salt in one arm affects sensors downstream. How much is a redistribution rather than an inventory correction?

## Method

Repeat both the geometry and moving-water calculations with their existing release increment removed only in proportion to the observational influence. Compare a launch conserving total salt after the standard update to the separately recorded input correction. Keep no-water-change checks and invariant tests. Report the mean and maximum inventory differences.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Before balancing, the mean absolute extra inventory changes are 4.10% for the geometry fit and 0.68% for 25-hour moving water. The maxima are 7.54% and 1.25%. The offset constrains both to below 2 × 10⁻¹⁷ of the starting inventory.

Despite that numerical agreement, 677 and 386 interval comparisons fail. Mean RMS errors are 445.51 and 428.41 µS/cm. Holding steady wins 148 and 141 of the 231 common cases.

The worst recovered-site increases are 1,589% and 72% respectively. The support cutoff alone does not limit the size of the offset relative to local concentration.

## Physics

A fixed concentration offset has the largest fractional impact on fresh water. Conserving the wrong starting inventory is also a different assumption from estimating an initial bias.

## Prediction

Both fall to nine wins of fifteen against the better aligned DSM2 sites.

## Decision

Reject this equal-offset correction and require a local capacity check for redistribution.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

A trial on previously studied historical starts. Corrections estimate the initial inventory only. Conductivity is a tracer surrogate. Hydraulics and forecast forcing remain identical. No automatic change to a public run.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-physics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-physics-20261229.json)
