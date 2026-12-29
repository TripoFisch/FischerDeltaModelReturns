# Do small offsets, bad readings or stale gauges erase the advantage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-noise-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A frozen final reading barely matters. Losing a whole set of gauges can erase the advantage over the original analysis on the matched five-site panel.

## Question

The reported conductivity gain is smaller than some plausible raw measurement perturbations. How stable is the difference on exactly the same target?

## Method

Use ±3% prelaunch perturbations to the 35 candidate meter streams within the inverse in isolation. Replace the newest available reading at each eligible site with its penultimate value in a separate case. Withhold every third gauge by stable order in three disjoint groups and retain all three. Preserve the raw target, the original solver and unchanged reconstruction constraints. Also report matched QUAL and persistence changes.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Changing input conductivity by +3% or −3% reduced overall relative error 0.328% or 0.344%. Both retained 12 of 15 strict wins. Repeating the previous reading retained 0.336%.

Dropping every third instrument at three different offsets left gains of 0.196%, 0.183% and 0.296%. At one offset mean matched error rose to 607.97 µS/cm, against 607.94 before correction. The other offsets kept 12 strict wins.

## Physics

Distributed observations reduce reliance on an individual report. Coverage loss is more consequential here than the last reading.

## Prediction

None of these changes added a nominal window loss above 5%. The same 96 of 231 comparisons beat holding steady.

## Decision

Keep broad geographic coverage as a separate issue-time check. A stale last value alone is a weak failure test.

## Limitations

Three percent is a sensitivity assumption, not a specification for any gauge.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-noise-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-noise-20261229.json)
