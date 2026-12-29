# Is a correction worth its salt inventory cost?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-price-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Forcing zero additional salt over the affected area still left major station losses.

## Question

A large forecast gain caused by adding salt at initialization needs a physical source and could conceal a boundary failure. Can redistribution alone correct the errors?

## Method

Take the registered moving-water and reach treatments and independently constrain their total initial increment to zero within affected water. Use paired positive and negative inventory balancing, then an alternative projection removing a volume-weighted mean over the active footprint with a positivity guard. Do not change the receiving sea, pools, gates or tributary boundaries. Check budgets and displacement of adverse effects over the whole Delta.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Inventory is allowed to change only as an explicit, fully reconciled issue-time analysis using stations outside the eight excluded gauges. No assimilation of future data. Require identical zero-control arrays and an independent test before any promotion. Flag changed inputs, incomplete support and extrapolations.

## Results

Balancing positive and negative updates in pairs gave mean RMSEs of 425.49 and 429.98 µS/cm for the contact and reach estimates, from 433.93. These won 101 and 98 times against holding and 13 and 12 out of 15 against QUAL. The number of station windows over the loss threshold remained 63 and 29.

Subtracting a common shift instead increased average relative error by 21.76% and 17.95%. The number of wins against holding fell from 96 to 89 and 79. The accounting checks passed, including nonnegative concentrations.

## Physics

A fixed total constrains the bookkeeping but cannot determine where an observation belongs. A common shift can be too large for weakly affected fresh water.

## Prediction

All four fall short of the spatial screen, including cases with modest absolute mean benefits.

## Decision

Reject these versions. Test a constraint inside the inverse problem where local support can limit the response.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-price-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-price-20261229.json)
