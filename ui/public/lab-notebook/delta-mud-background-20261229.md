# Can marsh and network backgrounds be updated independently?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-background-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A full week of earlier marsh readings reduces the largest absolute errors. The best unmodified week average narrowly fails the instrument check.

## Question

The broad inverse test and the western update improve different areas. Does a separation by influence overlap avoid competing corrections?

## Method

Apply the existing unmodified inverse as a common background on all 43 locations. Add only the unsupported fraction of the isolated western graph estimate in the remaining locations. Also compare its week-mean and its tide-detrended versions and a Cygnus-only alternative. Check the unit penalty, the lower half-day prior and a no-west identity. Preserve finite concentration, in-domain initial inventory and the operational control.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

With no western change the broad inverse reproduces its saved predictions exactly and averages 4,031.34 µS/cm in the marshes. Giving priority to existing station information and spreading the western update only in the remaining support brings that to 3,228.77 over 25 hours, 3,170.03 over one week or 3,171.74 after separating the daily and tidal oscillations.

The full week gives mean relative reductions of 15.89% overall, 10.56% in week two and 8.49% on the last day. Five of twelve beat holding. Under the original check the largest loss is 4.96%. With perturbations it reaches 5.17%. The tide-separated version also misses the limit.

Using only Cygnus gives a 20% short-window loss despite its strong mean result. Combining the week with a stronger network correction brings back losses above 7%. All 14 alternatives pass the extra November station test.

## Physics

The discrepancy lasts through many tides. An average over the prior week explains more than a single tidal day. The earlier salt content and continued delivery remain difficult to separate.

## Prediction

The minimum mean error does not satisfy the local non-regression test. Holding steady still wins most of the comparisons.

## Decision

Do not adopt the unbounded weekly update. Test partial trust and consistent multi-day residuals.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-background-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-background-20261229.json)
