# Can near-bed shear follow the actual velocity of the bottom layer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-shearwork-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Driving turbulence from the bottom layer did not recover the observed advance of the salt wedge.

## Question

Stress controlled only by depth-mean speed can vanish while the near-bed flow is still moving in the opposite direction.

## Method

Drive the original mixing-time relaxation with the absolute previous bottom-layer velocity scaled by its mean unstratified parabolic shape factor. Use a bounded alternative that takes the quadratic mean of the unscaled bed and bulk speed instead. Keep the density closure and outer salt concentration fixed. Run with and without material acceleration. A moving no-slip wall is not imposed.

## Measured

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

## Results

Using the unstratified bottom-profile factor gave maximum errors of 3.23 km at both grid lengths without advection and 4.14 and 4.27 with it.

Combining unscaled bed and bulk speeds in quadrature gave 5.33 and 5.16 for the maximum. With material motion the corresponding errors were 2.75 and 2.55.

All four choices increased the original swing error at both spacings. For example, the joint moving, bed-scaled option gave 3.77 at 250 m against 2.77.

## Physics

A bottom layer with density-driven motion cannot be converted back to a bulk speed as if an unstratified profile still held. Bounding its contribution was insufficient.

## Prediction

All variants passed the numerical controls. No variant passed both physical endpoint requirements.

## Decision

Reject the two near-bed stress surrogates here. The experiment does not measure actual bed stress.

## Limitations

Mean absolute distance errors in prototype kilometres. The maximum uses 35 distinct measured configurations. The minimum and the tidal swing use 32 complete pairs. All main arms settled under the original stopping test. The table’s complete and settled rows are overlapping checks, not separate samples. The 500 m and 250 m grids cover the same physical configurations. Historical scale distortion and imperfectly specified boundary forcing remain.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-shearwork-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-shearwork-20261229.json)
