# Can water moving in opposite directions near the bed and surface carry salt inland without adding spurious exchange at every tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-circulation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Balancing opposite layer flows reduced error at both Port Chicago sample positions in all six starts. The regional changes were very small and the last day got worse.

## Question

A paired jump depends on salt contrast alone. In a real channel the density force, bed stress, mixing and direction of current evolve in time. Can a locally evolving shear improve both the inland salt supply and tidal timing?

## Method

On the same western network and six starts as the previous exchange test, advance an equal-area lower and upper velocity anomaly from the hydrostatic horizontal density difference and bed stress. Keep the prescribed throughflow. Carry the excess salinity in each layer in balanced short loops between neighboring cells, closing each vertical return from continuity. Countercurrent case transports only the excess of the shear speed above the magnitude of the mean. Contrast full shear and erasing the vertical salt difference after each step. Include a density-only drive that omits drag as a source of shear. Split parallel connections by area, use common 5 m depth as a sensitivity, Chézy 50 and salinity slope as before. No spatial adjustment or fit to gauges. Compare with the unmodified controls and adjacent exchange. Validate the update on a uniform field, a stationary fresh control, a salt step and a reversed axis before scoring.

## Measured

Require volume and mass closure on the loops and maximum relative salt residual under 1e-6 in the replay. Keep positive concentrations. Preserve clocks, weights and all 43 measurement locations. Report overall station errors, adverse changes over 5% by lead, both Port Chicago positions, day 14, holding and paired DSM2 on identical measurements. Require improved regional mean and median, no >5% regressions, intact holding and competitor counts and improvements at both sample sites before considering another validation set. No direct promotion.

## Results

The 30 runs reproduced the full 43-site reference. Salt residual stayed below 4.47 × 10⁻⁸. Relative volume and salt discrepancies in the circulation step stayed below 2.0 × 10⁻¹⁶. The turnover limiter and concentration guard never activated.

With shear driven by the density contrast alone, nominal Port Chicago error fell from 2,458.06 to 2,447.03 µS/cm. The surveyed position went from 3,608.83 to 3,596.21. The regional mean changed from 433.93 to 433.88 across 233 station periods and the median was effectively unchanged. Day 14 went from 434.73 to 434.81.

Allowing only opposing flows gave 433.92 regionally. Moving the full velocity difference gave 434.27. Erasing vertical salt contrast after each step gave 434.25. No individual scored loss exceeded 5% for these four alternatives.

All variants won 96 of 231 against the last reading, 15 of 21 against DSM2 QUAL and 10 of 15 at better matched sites. The density-only mean of 851.47 against QUAL at 859.41 became 608.46 against 616.17 at the better matched sites. The unchanged reference there was slightly better at 607.94.

## Physics

The local pressure drive has the right sign to reduce the Port Chicago deficit. The path and coupling still do little for the regional average.

## Prediction

One additional nominal win and about 0.01% lower regional error are weak evidence given the station position uncertainty, unchanged median and adverse day 14.

## Decision

Retain this circulation calculation as an experiment. Test energy-limited mixing on real profiles and the same network.

## Limitations

The circulation conserves water and salt, while the split throughflow transports the depth average. It does not solve independent free surfaces or advect the full vertical anomaly with throughflow.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible. Vertical anomaly in this first test stays in the moving section during the depth-mean update and relaxes with turbulence. This is a reduced model of circulation, not a complete multilayer hydraulic solution.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-circulation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/layer-motion-circulation-20261229.json)
