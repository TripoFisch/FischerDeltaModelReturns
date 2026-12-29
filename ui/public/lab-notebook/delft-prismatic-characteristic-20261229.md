# Does any Delft momentum gain persist after reducing step length?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-characteristic-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The Dutch salt-front tradeoff survived halving the time step and the grid length in nine preselected cases.

## Question

A first-order departure interpolation could masquerade as physical mixing.

## Method

Repeat the full material and original calculation at half steps for the nine pre-existing profile witnesses 1, 4, 7, 13, 17, 25, 30, 31 and 35 on the 250 m grid. Split each prescribed discharge sample into two equal time intervals at unchanged discharge. Compare with their ordinary 250 m results and 125 m runs for the same nine cases. Keep incomplete minima missing. Record change in extrema and support.

## Measured

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

## Results

Halving duration at unchanged prescribed discharge altered the predicted maximum by 0.010 km on average in the moving calculation and 0.005 in the reference. The largest change across both extrema was 0.056 for the moving arm.

Refining 250 to 125 m moved the calculated maximum by 0.230 km on average in the moving arm and 0.111 for the reference. The worst individual endpoint change was 0.359 km.

On the finest grid the moving calculation reduced minimum error from 4.13 to 3.18 and swing error from 3.08 to 2.63. Maximum error rose from 2.72 to 3.92. Only three of nine maxima improved.

## Physics

Step splitting preserves the prescribed hydrograph. Spatial resolution matters more for this test than half-step interpolation.

## Prediction

The missed maximum persisted after both checks. The finest comparison is limited to the original nine witnesses.

## Decision

Retain the resolution diagnostics. Do not extrapolate nine fine-grid tests into validation of the whole flume.

## Limitations

Mean absolute distance errors in prototype kilometres. The maximum uses 35 distinct measured configurations. The minimum and the tidal swing use 32 complete pairs. All main arms settled under the original stopping test. The table’s complete and settled rows are overlapping checks, not separate samples. The 500 m and 250 m grids cover the same physical configurations. Historical scale distortion and imperfectly specified boundary forcing remain. The nine profiles are an overlapping subset.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-characteristic-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-characteristic-20261229.json)
