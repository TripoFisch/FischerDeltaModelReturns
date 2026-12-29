# Should a salt correction attenuate within one tidal excursion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tidecross-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Limiting propagation by the amount of water in each reach cuts 260 failing interval comparisons to thirteen. It gives up much of the mean gain.

## Question

Unlimited communication through a junction could impose the error in one sensor on an unrelated pool or gated connection.

## Method

Replace the geometry-only graph by the time-averaged water directly passing between each pair of cells, restricted to the previous 25 h. Compare relaxation over one half, one and two 25-hour periods against an undamped equilibrium on the same graph. Penalize volume at each site in proportion to water actually stored and retain external losses at the appropriate cell. Use no future hydraulic data.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Unlimited communication on prior transport lowers 433.93 to 394.24 µS/cm. It wins 14 of 15 on the closer DSM2 sites with 525.80 versus 616.17. The wider comparison is 17 of 21, 813.32 versus 859.41.

As the relaxation time shortens from 50 to 25 to 12.5 hours, the mean errors are 419.46, 423.05 and 425.87. The failing counts fall from 47 to 28 to 13. Holding the last value loses 103, 101 and 101 of 231.

On the shortest horizon for propagation the worst newly recovered station result is still 6.45% worse. Shortening the spatial reach also reduces the magnitude of the change to the initial inventory.

## Physics

Weighting reach storage and actual water passing the cell suppresses some long-range leakage but misses the order of tidal changes.

## Prediction

All four options are useful diagnostics and fail the station guard.

## Decision

Reject the static alternatives. Take the time sequence of exchanges into the next test.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

A trial on previously studied historical starts. Corrections estimate the initial inventory only. Conductivity is a tracer surrogate. Hydraulics and forecast forcing remain identical. No automatic change to a public run.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tidecross-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-tidecross-20261229.json)
