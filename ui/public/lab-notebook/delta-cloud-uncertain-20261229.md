# What if only the part of a residual that survives both gauge and tide uncertainty can be used?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-uncertain-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Uncertainty weighting and a prior transport inverse reduce the damage from the stationary water graph. At least nine interval failures remain.

## Question

Small errors in salinity placement and measurement scale can drive large network changes.

## Method

Subtract a three-percent range of the earlier readings, compare to one robust within-tide spread, and as a separate trial require consensus on earlier residual sign during ebb and flood. Include a blend with the 25-hour regularized transport inverse. Freeze all masks and all parameters before any score. No adjustment based on which original stations win or lose.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Subtracting a robust within-tide spread yields 424.84 µS/cm with 27 failures. A three-percent scale allowance yields 422.67 with 36. Their worst restored-site increases are 10.52% and 5.52%.

Combining with the earlier inverse yields 427.02 with 13 failures. Adding the spread allowance to that blend gives 428.81 with nine failures. The latter beats holding the last reading 99 times in 231 and 23 of 48 at excluded gauges.

The spread-controlled blend beats the five better matched DSM2 stations on 12 of 15 comparisons at 604.23 versus 616.17. The average errors are lower but the local gate still fails.

## Physics

A large within-tide spread can arise from phase or geometry as well as instrument noise. It cannot identify which branch should carry a correction.

## Prediction

The blend is less aggressive but has no acceptable range under the original controls.

## Decision

Reject the tested blends. Check connectivity and repeat measurement shifts on the parcel solution.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

A trial on previously studied historical starts. Corrections estimate the initial inventory only. Conductivity is a tracer surrogate. Hydraulics and forecast forcing remain identical. No automatic change to a public run.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-uncertain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-uncertain-20261229.json)
