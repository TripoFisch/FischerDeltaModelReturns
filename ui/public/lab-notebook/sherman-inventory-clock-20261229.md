# Can the initial water itself say when local mixing should change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-inventory-clock-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Renewing the local water did not tell us when to change mixing.

## Question

A five-day winner could be compensating for an inaccurate cold start. Test a mechanism based on the remaining local fraction of original water, independent of forecast date.

## Method

Use the saved discharge and wetted volume to update a local residence proxy in each of the five island reaches and a shared control volume. Move continuously from low-order face mixing toward the reference limiter as the original water leaves. Test a one-way throughflow estimate and a gross renewal alternative. As a competing mechanism, apply extra smoothing only at strong local reversals resolved in the recent past. Do not use later readings, future flow or a calibrated day cutoff. Confirm no effect at zero strength, common time integration and exact donor-receiver salt equality. Challenge all station windows and supplemental gauges.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

The no-change run was exact. Passage, gross, shared-passage and shared-gross rules increased mean relative conductivity error by about 0.025–0.031%. All four lost slightly in week two.

A reversal-only rule increased the regional average by 0.097% and the second week by 0.128%. Every trial kept 96 of 231 wins over holding and 10 of 15 against the better aligned QUAL series.

## Physics

Renewal based on gross motion can count returning water repeatedly. Throughflow alone cannot identify whether it carried a new salt source.

## Prediction

None of the five clocks produced the required improvement, despite avoiding large individual losses.

## Decision

Reject the renewal and reversal switches.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-inventory-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-inventory-clock-20261229.json)
