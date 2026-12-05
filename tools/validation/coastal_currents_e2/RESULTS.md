# Coastal transport feasibility: exact budgets, unacceptable gradients

This four-hour development experiment is **rejected**. Its linear constraints can be satisfied, but the minimum-energy nodal velocity correction creates sharp spatial gradients. It is not a production candidate, and no full-cohort radar or dye replay was run with it.

The question was declared at **2026-12-05 06:33:59 UTC**, after the E1 coastal-current and dye outcomes were known. The plan SHA256 is `531058ca7455e7f1493d8072e57723f9b28f1f454aeb3d5fd75b6c40bfc5680f`. These are four fixed, already exposed hours from the same retrospective cohort, not independent validation events. No observation values selected the hours, solver settings, constraints or weights.

## Why this was necessary

E1 matched the Bay discharge at each shared edge under the production midpoint quadrature, but an additional, explicitly post-outcome diagnostic found increased depth-transport divergence in the projected coastal velocity field. Across 337 hours, the area-weighted RMS of triangle-mean `div(H u)` increased from **0.000614787 to 0.000675701 m/s** (+9.91%). In the 83 triangles touching the seam, the unweighted RMS increased from **0.00272815 to 0.00401723 m/s** (+47.25%). The remaining triangles changed by +0.00245%.

Here `H` is published depth plus water level; `H` and velocity are linear within each triangle. The exact triangle-mean divergence is `mean(H) div(u) + grad(H) dot mean(u)`. This diagnostic does **not** include `d eta/dt` and is not an observed water-level error. Both branches have identical water levels, however, so their difference is an added continuity residual with no compensating storage tendency. It is also not a claim that correcting the boundary can repair the pre-existing source-model and interpolation errors.

The E1-minus-control global added boundary flow has RMS **0.0413 m3/s** under production `mean(H) * mean(u)` edge quadrature, but **1,210.69 m3/s** under the exact quadratic `H*u` product integral. Most of that difference comes from depth/normal-velocity covariance along land edges. The exact divergence theorem closes to better than `5e-9 m3/s`. The pre-existing exact net boundary-flow RMS was about **687,748 m3/s**, so the increment is about 0.176% of that large baseline flux; the material regression is localized spatial continuity, not newly discovered tracer loss. These findings changed the adoption decision: E1 remains experimental. See the [E1 experiment](../coastal_currents/RESULTS.md).

## Fixed E2 construction

At indices **0, 72, 168 and 336** (21 November 00 UTC, 24 November 00 UTC, 28 November 00 UTC and 5 December 00 UTC), start from the frozen section-corrected control and minimize the volume-lumped kinetic increment:

`sum_i M_i (du_i^2 + dv_i^2)`, where `M_i = sum_touching_triangles area * mean(H) / 3`.

Every triangle must have zero **added integrated** `div(H u)`. Every one of the 66 shared edges must match the negative of the Bay's exact outward product integral, using each side's own depth and level. Every one of the 29 land edges must have zero added exact-product flow. The 94 outer-open edge flows are free to balance the imposed transfer. This preserves the control's existing triangle continuity residual; it does not claim to eliminate it.

For edge endpoints `a,b`, the exact flux is the outward edge-normal vector, including edge length, dotted with `[(2 Ha + Hb) ua + (Ha + 2 Hb) ub] / 6`. Both donor and receiver use that quadrature. The 1,217-node mesh provides **2,434 velocity unknowns and 2,338 constraint rows**. This count leaves at least 96 algebraic free dimensions; it does not prove rank or good conditioning.

The mass-whitened, row-normalized system used LSMR with fixed `atol=btol=1e-12`, `conlim=1e12`, 20,000 maximum iterations and no damping. All four terminated with code 1 after 3,730–3,795 iterations. The reported condition estimates are iterative estimates, not a rank certificate.

## All four results

The fixed checks required maximum absolute cell/join/land constraint residual at most **0.01 m3/s**, both before and after float32 serialization, and maximum speed and triangle velocity-gradient norm at most **twice the control**. No thresholds were changed after these results.

| Hour index | Float64 maximum residual (m3/s) | Float32 maximum residual (m3/s) | Maximum speed/control | Maximum gradient/control | Maximum added speed (m/s) |
|---|---:|---:|---:|---:|---:|
| 0 | 0.000007628 | 0.011084 | 2.01769 | 26.14293 | 1.84720 |
| 72 | 0.000009398 | 0.009041 | 3.05529 | 7.83170 | 1.95754 |
| 168 | 0.000004849 | 0.006814 | 1.51616 | 4.87431 | 0.73748 |
| 336 | 0.000002192 | 0.007252 | 3.00833 | 11.33093 | 1.44568 |

All four pass the float64 transport constraints. Three pass the float32 constraint check; hour zero exceeds it. Only hour 168 passes the speed check. **All four fail the gradient check.** Values in the last three columns use the float32 fields; the complete receipt retains both precision levels and every cell/join/land residual summary. Total compute cost was **1.063 CPU seconds, 231.9 MiB peak**, on one CPU, within the fixed 3 GiB and ten-minute limits.

## Decision and next design question

The equality constraints are feasible at double precision. The minimum of the declared lumped-mass-weighted increment norm in this continuous nodal representation does not control short spatial oscillations sufficiently. This is a lumped norm, not the exact consistent-mass kinetic-energy integral. The result does not prove that no acceptable continuous nodal solution exists; it rejects this fixed construction. No additional weights, solver tolerances or hours were tried.

The next design work should examine a compatible face-flux or H(div) reconstruction and whether the seam resolution supports the imposed local transport. Such a representation can make cell and shared-face budgets part of the carried field itself, but would require a declared interface to the particle solver and an independent accuracy test. A fitted roughness parameter is not established by these four failures. There is **no new observed-current, spill, ecology or forecast-skill claim** from this experiment.

The evidence archive contains the immutable plan, executed source, focused mathematical tests, all four full results, exact saved solution arrays, and the diagnostic that prompted this test. The source archive SHA256 is `0530e618f0341e2043d52f44b78c99f75e8791e3e817447ca37eaa1e68ddee50`; the input-series SHA256 is `300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c`. Reproduce with `python tools/validation/coastal_currents_e2/feasibility.py HROOT NEW_OUTPUT`, using the frozen `HROOT/results/fields-h2` geometry and series. The full-field provenance belongs to the linked E1 experiment; this bounded archive is not a substitute for those source fields.
