# Does a resolved water path tell us more than the channel directions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-wake-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Resolving the shape of the junction with steady flow slightly increased salt error at every tested resolution.

## Question

The long island ending just below a junction can keep the two streams apart. A solution on the mapped footprint might assign incoming water differently at ebb and flood.

## Method

Build a local steady flow diagnostic on the connected water pixels and a terrain-depth sensitivity. Resolve flux partition by harmonic potential constrained by signed model face flows on four finite gates. Carry a passive mass fraction along the resulting directed outflows. Use depth weights and a uniform-depth alternative. Include a coarser-grid stress. The geometry is taken from independent imagery. Apply only a feasible mass-conserving two-by-two exchange in the one-dimensional salt solver. Report unresolved or disconnected boundaries, convergence and paired results across all six starts. Do not infer water-level changes from this diagnostic.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Require valid hydraulic pairing at all active times, closed local water budgets below 1e-6 of throughflow, bounded fractions, support for all four ports and the same direction of regional effect across grid and depth choices. A steady friction surrogate omits inertial effects and is diagnostic only.

## Results

The 10 m connected mask contains 19,714 cells. All four openings were represented. The maximum relative water mismatch was under 5.2 × 10⁻¹¹. The peak relative salt residual was under 4.5 × 10⁻⁸.

The depth-weighted solution raised the 233-pair mean from 433.925 to 433.948 µS/cm. The uniform and 20 m alternatives gave the same rounded value. The regional mean relative increase was about 0.009%, with a 0.012% increase in week two.

At five selected gauges, mean RMSE was 608.05 against 616.17 for QUAL. The number of wins stayed at 10 of 15. The enlarged verification set also showed a small increase in error.

## Physics

Steady pressure-driven flow has no memory of the preceding tide. Agreement across two grid sizes does not establish that the plume follows that solution.

## Prediction

The sign resisted changes to the depth weights and grid spacing. It was adverse.

## Decision

Reject the steady partition as a replacement. Carry the mapped openings forward as a geometric check.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-wake-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-wake-20261229.json)
