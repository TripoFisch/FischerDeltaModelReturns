# Will limiting mixing by buoyancy improve the water reaching both Port Chicago and inland gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-portability-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Limiting mixing by the energy needed to lift saltier water improved the two Port Chicago estimates in all six starts. It did not reduce regional or last-day error.

## Question

Using a mixing energy budget reduced velocity error at eight of nine site-months but failed at one site. Test the same physical term on modeled water with no measurements in the solver.

## Method

Use the existing six frozen water runs, network and sampled positions from layer-motion-circulation. Carry the layer concentration difference between steps. Advance pressure and drag with the same semi-implicit lower-velocity solve as the field experiments. Relate available mixing energy to the potential energy cost of homogenizing the actual vertical contrast. Compare the ordinary moving stress, its buoyancy-limited version, buoyancy-limited transport only during opposing flows and the pressure-only source without the drag contribution to shear. Estimate pressure exclusively from modeled local cell contrasts. Keep depth and roughness unchanged. Use the same energy budget formula at every face. Preserve the scalar sign, masses, nonnegativity, timing and the 43 original observations. Apply no site correction.

## Measured

Recheck all synthetic conservation and orientation cases. Require relative network residual below 1e-6, improvement in both Port Chicago positions, regional mean, median and last day with no 5% adverse short or full period, no loss to holding or DSM2 and no unstable new shear. Compare one rule at all sites on full, first five days and late support. No mixing of best local methods.

## Results

The six reference runs and 24 alternatives conserved salt to a relative discrepancy below 4.47 × 10⁻⁸. The local salt and volume discrepancies were below 2.2 × 10⁻¹⁶. All concentrations remained nonnegative. No concentration clipping or turnover limiting was needed.

With the buoyancy cost, the nominal location changed from 2,458.06 to 2,436.56 µS/cm, the surveyed position from 3,608.83 to 3,580.04. Mean regional error rose from 433.93 to 434.25 across 233 periods. Omitting the cost gave 434.24. Restricting exchange to opposing flow gave 433.92. With just pressure supplying the shear it was 433.90.

Day 14 rose from 434.73 to 435.83 for the full energy limit and 434.87 for the pressure-only form. No station loss exceeded 5% in any reported window. Median change was effectively zero. Holding wins stayed at 96 of 231.

The full energy limit won 15 of 21 versus DSM2 QUAL, averaging 851.46 versus 859.41 µS/cm. On the 15 more closely matched comparisons it won 10 and averaged 610.87 versus 616.17. Opposing-only transport remained at 14 of 21.

## Physics

A physical rule can improve a measured velocity profile yet fail to improve the salinity delivered downstream. Carrying the layer contrast through the mean-flow calculation remains unresolved.

## Prediction

The small nominal gain against QUAL did not extend to day 14 or holding. No version cleared the regional checks.

## Decision

Keep the unchanged solver. Test transport of vertical salt differences through the channel network before revisiting the mixing rate.

## Limitations

The field pressure study and the network study use different sources of gradient and different clocks. The gauges in this table did not set any velocities or mixing rates.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible. The hydrostatic pressure gradient is estimated at the mesh scale. Unlike the diagnostic, this uses neither field salinity gradients nor observed current profiles to step the model. Historical boundary water remains reconstructed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-portability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/layer-motion-portability-20261229.json)
