# Can a fractional discrepancy keep the fresh end from acquiring marine salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-fraction-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A bounded fractional update improves the typical case and leaves 37 station intervals beyond tolerance.

## Question

At the fresh end, adding a coastal conductivity residual in absolute units can overwhelm the local concentration.

## Method

Use the same earlier paths with a signed fractional concentration update reconstructed from a log ratio of paired 25-hour means. Limit the ratio to the same earlier amplitude scale as the additive residual. Propagate log corrections on the paths before exponentiating with the local nonnegative starting concentration. Retain a second control with a hard requirement that adjacent phases agree on the sign of the error.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The log-ratio version averages 421.12 µS/cm across 233 launches and stations. It improves 203 and beats the last reading on 104 of 231. The equal directional additive alternative averages 421.49 with 40 failures.

Against DSM2 at the five better aligned sites the fractional version wins 13 of 15 at 589.71 versus 616.17. It increases error on at least one recovered station by 8.87%.

Restricting the additive signal to a consistent sign across earlier phases gives 422.31 with 36 failures. Its largest increase on recovered support is 22.28%.

## Physics

Multiplying by the local concentration protects a fresh cell from a large direct dose. The surrounding water can still deliver an incorrect initial condition.

## Prediction

Neither a relative scale nor a sign rule clears the full screen.

## Decision

Reject both versions. Require support from actual movement as well as concentration.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

A trial on previously studied historical starts. Corrections estimate the initial inventory only. Conductivity is a tracer surrogate. Hydraulics and forecast forcing remain identical. No automatic change to a public run.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-fraction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-fraction-20261229.json)
