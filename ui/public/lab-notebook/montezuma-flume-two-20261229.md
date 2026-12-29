# Does resolving the laboratory tee in two dimensions preserve throughflow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-flume-two-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Letting water turn inside a two-dimensional junction gave much better splits than the one-dimensional losses. Halving cell size worsened every prediction. The one close result disappeared.

## Question

How much of the measured split and pressure change does the native flooded-area solver recover when given the actual junction geometry?

## Method

Model the tee as a full-width two-dimensional wet footprint with three open faces. Compare explicit and semi-implicit surface treatments, grid resolution and coupling time, with no prescribed split.

## Measured

Signed branch and main discharge fractions, interior pressure profiles, boundary transfer and observed gauge spread, exact water continuity and invariance under reflection.

## Results

The measured side shares were 14.9%, 30.8% and 40.9%. The fully settled semi-implicit runs gave 28.75%, 41.81% and 40.58% at eight cells across, then 31.85%, 45.70% and 44.36% at sixteen. Only one of three passed the 3% meter check on the coarser grid, none on the finer grid.

Average absolute share error was 8.40 points, compared with 21.13 for an even split and 39.89 for the earlier one-dimensional jet loss. The average of the three internal-level RMS errors fell from 6.62 to 2.87 mm. With finer cells these improved figures slipped to 11.77 points and 3.45 mm.

All semi-implicit outflows remained physical. The largest closure error was under one part per million. Mirror, still water and nominal edge-stage checks passed. All grid shifts exceeded three points against a 0.5-point limit. Changing roughness between 0.008 and 0.010 left mean error at 8.37 to 8.42 points. Other inflow and tail checks gave 7.64 to 10.50 points.

The explicit update failed the settling test for the smallest branch share on both grids and for the largest on the fine grid. Quartering the outer time step left the smallest case unsettled. The other two changed by less than 0.02 points. Per protocol the explicit solver did not advance to additional sensitivities.

## Physics

A resolved throughflow resists turning. Its separation and recovery still depend strongly on the cells around the corner. Good stage alone could conceal a large branch-flow error.

## Prediction

Laboratory results improved substantially, but the split is resolution-sensitive and misses the smaller branch fractions. This was a measured flume replay, with no forecast or marsh score.

## Decision

Reject the direct transplant to Sutter and Steamboat. Investigate which velocity controls the loss at a dividing junction before adding any fixed coefficient.

## Limitations

A horizontal depth average cannot resolve every separation vortex. These are short controlled flumes with published width averages and limited source verification.

## Reproduction

Use the same 2.1.3 native build and reduced measurements as the one-dimensional study. Run flume_two.py med for each scheme with still reference mirror, then low, med and high with reference fine, plus quick for explicit only.

Run flume_two_score.py nominal. For the admitted semi-implicit method run each case with smooth rough center equal_samples lower upper. Run flume_two_score.py review.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Compared explicit and semi-implicit water updates at two resolutions. The finer grid removed the apparent agreement at high diversion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-flume-two-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-flume-two-20261229.json)
