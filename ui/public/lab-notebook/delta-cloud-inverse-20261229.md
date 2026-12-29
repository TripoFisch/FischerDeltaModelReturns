# Can tidal excursions locate water the section has not yet seen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-inverse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Tracing meter differences backward through the tide improved 207 of 233 station starts with no loss above the site limit.

## Question

A forward tag only updates recent downstream water. During a reversal the same meter can constrain water on both sides of the section. Does inverting the measurement footprint make an improvement?

## Method

Use the same prelaunch flow and bounded innovations. Back-propagate sensitivity to station readings through the tide using a transpose of the documented linear channel approximation. Solve a regularized least-squares innovation fit on the prior state, then move the increments through the same water to issue. Require an adjoint identity check. Compare a nonadvected local prior and two regularizers, with one unit or four units of prior penalty relative to a station day. Guard against large signed corrections or spurious poorly constrained modes. Do not fit parameters to later station errors.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Inventory is allowed to change only as an explicit, fully reconciled issue-time analysis using stations outside the eight excluded gauges. No assimilation of future data. Require identical zero-control arrays and an independent test before any promotion. Flag changed inputs, incomplete support and extrapolations.

## Results

With unit regularization, average station RMSE changed from 433.93 to 433.13 µS/cm. Individual relative changes averaged −0.336% with median −0.176%. Week two averaged −0.215%. Day 14 changed from 434.73 to 434.47 on 220 eligible runs. Four times the penalty yielded 433.72 and a −0.087% average change.

Against QUAL across five matched sites, wins rose from 10 to 12 of 15 at 607.26 versus 616.17 µS/cm. Across seven sites, wins rose from 14 to 16 of 21 at about 852.7 versus 859.4. In the first five days the five-site count rose from 10 to 11 at 592.4 versus 606.9. Wins against a held reading remained 96 of 231 and 23 of 48 at the eight withheld locations.

The zero treatment reproduced all six original forecasts. Both penalties cleared the 5% station screen and the restored checks. The largest additional-station screen loss for the unit case was 0.30%. Every transpose dot-product check passed the 1e−9 tolerance.

## Physics

The prior flow field limits which readings could be explained by the same body of water. The penalty constrains unsupported changes. The prior transport approximation simplifies storage exchanges and uses the containing cell to represent a station.

## Prediction

Small gains occur at many sites. This is preliminary evidence in overlapping development periods, below the scale at which we can claim a site-specific physical correction.

## Decision

Advance the unit treatment for input, clock, holdout and transfer checks. No public selection on this evidence.

## Limitations

A larger win count is sensitive to close pairs. These are conditional historical runs, and the uncertainty of each meter is not known.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-inverse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-inverse-20261229.json)
