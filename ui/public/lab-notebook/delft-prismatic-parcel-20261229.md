# Is the shorter salt intrusion a numerical artifact of velocity interpolation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-parcel-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Preserving a sharper velocity profile softened the loss of maximum intrusion, without removing it.

## Question

Linear interpolation on the vertical mesh can erase the velocity jump across a halocline. A shape preserving cubic might transport it with less smoothing.

## Method

Use limited Hermite velocity interpolation within each vertical interval of the characteristic method. Preserve constant endpoints and bound each interpolated value by its two neighbors. Leave the horizontal interpolation and all tracer fluxes unchanged. Compare against both linear interpolation and unadvected flow at the two main resolutions. Confirm a uniform profile and zero source.

## Measured

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

## Results

The limited cubic reduced maximum error relative to linear interpolation from 3.06 to 2.84 km at 500 m and from 3.33 to 3.10 at 250 m. The previous non-advected calculation remained closer at 1.96 and 1.94.

At 250 m the swing error fell from 2.52 to 2.50 and 29 of 32 improved relative to the original 2.77. Minimum error was 2.79 against 2.76 with linear interpolation.

The cubic remained bounded between neighboring layer values. The zero-source check stayed at zero and the neutral-density run retained the prescribed water flux.

## Physics

Interpolation of velocity is a contributor to front motion. It does not explain the full difference. The limiter affects only velocity at departure.

## Prediction

A partial recovery relative to the unsuccessful moving calculation failed the earlier reference.

## Decision

Reject replacing the existing tank benchmark. Keep both interpolation methods for controlled comparisons.

## Limitations

Mean absolute distance errors in prototype kilometres. The maximum uses 35 distinct measured configurations. The minimum and the tidal swing use 32 complete pairs. All main arms settled under the original stopping test. The table’s complete and settled rows are overlapping checks, not separate samples. The 500 m and 250 m grids cover the same physical configurations. Historical scale distortion and imperfectly specified boundary forcing remain.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-parcel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-parcel-20261229.json)
