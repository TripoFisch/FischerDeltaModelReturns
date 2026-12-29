# Do the islands separate incoming plumes through the next junction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-branch-front-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Ordering the water moved the simulated salt closer to Antioch, but made the full station network worse. The early QUAL advantage disappeared.

## Question

A local change of dispersion at Antioch hurt remote stations. Test a different hypothesis that channels around a marsh preserve a concentration contrast beyond the first shared cell.

## Method

On the fixed water solution compare the original reference and a zero-exchange-change control against finite storage of two donor populations at confluences. Use a volume-weighted constraint to preserve each parent flux and its tracer exactly. Test ordered re-entry of displaced water, mixed pool and a distance-limited path. Only modify channels identified in the map and signed path inventory. Require convergence to the original when no route is active. Compare affected and distant gauges together.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

The mixed, ordered and gradually mixed versions lowered mean relative Antioch error by 1.50%, 1.14% and 1.15%. Across the network errors rose by 1.59%, 0.76% and 0.78%. In week two the increases were 2.13%, 1.03% and 1.06%.

Against DSM2 QUAL at the five closer matches, the mixed version won 15 of 15 first-five-day comparisons, up from 10. Mean station error was 592.32 µS/cm against 606.86 for QUAL and 593.32 for the starting model. Fourteen wins survived the measurement stress. At full duration the mixed result reverted to 10 wins with 613.27 µS/cm versus the control’s 607.94.

The ordered version won 11 of 15 full-duration strict pairs, but only 13 of 21 wider pairs, down from 14. At Dutch Slough the November 2 full-run loss was 14.13%. All three proposals lost two held-reading comparisons and failed the newer November verification as well.

## Physics

The two subcells exchanged equal salt and the identity control reproduced the existing model. Subcell ordering and the choice of advection formula have different effects.

## Prediction

Neither local improvement nor an early win count survives the broad station tests. Salt errors rise after the first few tides.

## Decision

Reject all three variants for the model. Test geographic isolation and the effect of renewing the initial inventory separately.

## Limitations

The five days are slices of retrospective tests. Successful shorter comparisons do not demonstrate superior issued forecasts.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-branch-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-branch-front-20261229.json)
