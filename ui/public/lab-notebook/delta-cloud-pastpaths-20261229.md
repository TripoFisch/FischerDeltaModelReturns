# Can tidal paths reveal errors in an unmeasured pool?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-pastpaths-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The upstream estimate is stronger on average. None of the directional methods adequately constrains local losses.

## Question

A calibration error can travel through two bends and return to its original channel, despite a weak shortest-path link.

## Method

Average the last 25 h of individual five-minute transport transitions, with competing outlets and water entering the domain. Calculate the hitting probabilities of earlier gauge water in the forward and reverse directions with an exponential 25-hour lifetime. Use these to carry the bounded residual either downstream or toward the upstream supply. Compare an equal blend to each directional estimate separately. Retain ineligible and held sites as independent verification, never as forcing.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Following the past flow forward gives 422.63 µS/cm. Following the source upstream gives 420.58 and their equal blend gives 421.49, against 433.93. The three beat the last reading 101, 105 and 104 times in 231.

With the upstream update 200 of 233 improve overall but 61 interval checks fail. Forward and equal weights fail 47 and 40 respectively. All three beat the more closely aligned DSM2 sites in 12 of 15 comparisons.

The largest recovered increases are 49.01%, 14.74% and 8.35% respectively. The perturbation checks also expose large sensitivity at Rough and Ready Island.

## Physics

A time-averaged direction can omit a reversal before the parcel encounters the next branch. An upstream influence calculation is useful as a measure of connection.

## Prediction

Directional averaging gives a small improvement with unacceptable exceptions.

## Decision

Reject each update and test five-minute paths in chronological order.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

A trial on previously studied historical starts. Corrections estimate the initial inventory only. Conductivity is a tracer surrogate. Hydraulics and forecast forcing remain identical. No automatic change to a public run.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-pastpaths-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-pastpaths-20261229.json)
