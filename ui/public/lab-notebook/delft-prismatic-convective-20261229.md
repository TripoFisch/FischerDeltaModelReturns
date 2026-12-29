# What if the moving salt front also transports the shear that helps drive it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-convective-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Following moving parcels predicted the retreat of salt better but left the flood intrusion too short.

## Question

At the nose of a salt wedge the previous momentum model accelerates each vertical profile in place. A parcel reaching that section has a velocity history elsewhere.

## Method

Use a backward characteristic step on last-step layer velocity before the original implicit vertical solve. Use horizontal layer speed and vertical relative speed integrated from continuity in normalized depth with no transport through bed or free surface. Interpolate linearly over adjacent sections and layers, clamp at boundaries, then apply the same prescribed-discharge constraint. Never change the tracer equation. Compare against a recompiled original.

## Measured

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

## Results

On the 500 m grid the minimum-reach error fell from 3.54 to 2.74 km and the swing error fell from 2.53 to 2.32. The maximum-reach error rose from 1.96 to 3.06. Its signed mean went from +0.07 to −2.26 km.

At 250 m the minimum improved from 3.60 to 2.76 and the swing from 2.77 to 2.52. The maximum worsened from 1.94 to 3.33. The swing improved in 29 of 32 cases at each spacing but only ten maxima improved on the finer grid.

For the full set of new families, the largest salt residual was below 3.5×10⁻⁹ and the largest mismatch in layer-summed flux below 1.9×10⁻¹⁴. A fresh inlet produced no salt. The earlier controls agreed at all three spacings.

## Physics

The method follows horizontal motion and motion through the normalized depth coordinate before adjusting the velocity profile to the prescribed discharge. This redistributes momentum and never adds a tracer source.

## Prediction

Despite a broad swing improvement it missed the joint endpoint criterion at both spacings.

## Decision

Reject the replacement. Keep the per-case counterexamples and the fixed-water comparison.

## Limitations

Mean absolute distance errors in prototype kilometres. The maximum uses 35 distinct measured configurations. The minimum and the tidal swing use 32 complete pairs. All main arms settled under the original stopping test. The table’s complete and settled rows are overlapping checks, not separate samples. The 500 m and 250 m grids cover the same physical configurations. Historical scale distortion and imperfectly specified boundary forcing remain.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-convective-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-convective-20261229.json)
