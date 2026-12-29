# Does turbulent memory let the salt front move without losing its inland reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-delft-shear-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Allowing turbulence to adjust gradually improved the salt front’s travel in 30 of 32 Dutch experiments on both grids. The inland limit still had a larger error than the density control.

## Question

When water slows, turbulence and buoyancy change on different clocks. Does instantaneous suppression of mixing explain the flume endpoint tradeoff?

## Method

Use the 35 distinct Rigter tidal flume runs and unaltered prior water. Compare the eight-layer density control (6) and moving-layer control (10). Keep velocity transport for three alternatives. Relax the stratification limiter toward its local value over one layer mixing time, use a layer-scale finite velocity difference including turbulent speed in the shear, or use the larger of adjacent density gradients as a barrier to mixing. Apply the same choices to every trial. No calibration to endpoints. Test 500 and 250 m grids. Retain a fresh and neutral limit.

## Measured

Use the measured appendix endpoints, one vote per distinct test. All 35 maxima and 32 minima and swings, mean absolute errors in prototype kilometres. Require lower retreat, maximum and swing errors against the density control on both grids and inspect the moving control. Keep unsettled runs, solver failures, salt balance, bounds and volume residuals visible. Stop on failed controls. No local coefficients inferred from the tank.

## Results

All 350 eight-layer calculations ran. The normalized salt concentration stayed in [0, 1]. The largest salt residual was 3.34 × 10⁻⁹. The adjacent-interface variant settled in 31 of 35 cases on each grid. The other four variants settled in all cases.

On the 250 m grid the mean absolute errors in maximum reach, retreat and travel were 1.94, 3.60 and 2.77 km for the density control. Moving the layer velocity gave 3.33, 2.76 and 2.52 km. Relaxing the mixing limit over time gave 3.19, 2.76 and 2.47 km.

At 500 m resolution the density control gave 1.96, 3.54 and 2.53 km. The delayed response gave 2.94, 2.75 and 2.28 km. Adding turbulent velocity near slack left a 3.35 km inland limit error on the fine grid. Extending the strongest interface to nearby layers raised it to 12.20 km.

## Physics

The amount of salt retained around slack water matters for how far the front moves. Limiting mixing in neighboring layers trapped too much salt in some runs.

## Prediction

No treatment reduced all three errors on both grids. The laboratory supports another test of the mixing timescale. The Bay still needs an independent check of the inland limit.

## Decision

Keep the density control. Test whether the moving layers conserve the correct momentum through reversal before changing the mixing rule again.

## Limitations

These are repeated computations on 35 physical tests. Three lack a reported minimum. Distances refer to the equivalent full-scale estuary.

Daniëls appendix A.1, archived input hash from rigter.py. Previously examined trials, no independent verification dates. Laboratory clock only. Preserve all observed endpoints and missing minima. No direct Bay activation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-delft-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-delft-shear-20261229.json)
