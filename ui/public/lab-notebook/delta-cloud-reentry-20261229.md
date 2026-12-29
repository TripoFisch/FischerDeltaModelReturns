# Does the moving median persist outside the six paired replays?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-reentry-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

On a separate September launch, 40 of 42 station errors fell. Most still lost to holding the last reading.

## Question

A small advantage over another initialization may reflect the particular calendar.

## Method

Recreate all needed histories for September 18. Preserve baseline inversion and weekly identity and include original geometry without salt update. Freeze the transported median and both mixed orders, then check each against this distinct period and the seven-day local adjustment independently. Report any degradation at excluded or recovered sites in conductivity units. Use a second earlier input operator if eligibility differs between methods. No use of earlier periods to adjust any individual coefficient.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The independent date went from 493.88 to 491.21 µS/cm for the moving median, 491.38 for the other backtracked estimate and 491.74 for the week alone. The highest full-window increase for the median was 0.66%.

All variants kept 11 wins against holding, which averaged 451.90. No concurrent DSM2 comparison is supplied.

## Physics

An additional launch separates a calendar-specific pattern from one that can recur. Previous development work used this date for different hypotheses.

## Prediction

The direction of improvement repeated. The number of useful wins over a naive estimate did not change.

## Decision

Keep the result as corroboration only. Do not generalize it to issued forecasts.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-reentry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-reentry-20261229.json)
