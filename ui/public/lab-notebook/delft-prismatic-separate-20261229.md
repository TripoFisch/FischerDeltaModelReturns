# Does horizontal acceleration have the same effect as following motion through depth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-separate-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Neither carrying only horizontal motion nor carrying only vertical motion rescued both limits.

## Question

Horizontal advection and continuity-driven relative vertical motion can drive momentum in different directions.

## Method

Ablate vertical displacement and horizontal displacement separately in the new step. Retain the same depth, previous velocity and pressure gradient. Both ablations remain diagnostic. As a sign control reverse the whole departure direction on the coarse grid. Compare magnitudes against the complete step.

## Measured

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

## Results

At 500 m, horizontal motion alone gave maximum error 2.62 and swing error 2.35. Vertical motion alone gave 2.29 and 2.49. The reference gave 1.96 and 2.53.

At 250 m horizontal motion gave 2.80 and 2.55. Vertical motion gave 2.96 and 2.69. The corresponding minimum errors were 2.86 and 2.87 compared with 3.60.

Reversing the displacement on the coarse grid gave 5.16 for the minimum, 3.24 for the maximum and 3.07 for the swing. Only two of 32 swings improved.

## Physics

The sign test is consistent with a directional mechanism. The change in ordering at finer resolution cautions against a claim about the dominant component.

## Prediction

The two components separately still shorten the maximum penetration too much on average.

## Decision

Reject either component alone. Retain the signed test for diagnosing the next formulation.

## Limitations

Mean absolute distance errors in prototype kilometres. The maximum uses 35 distinct measured configurations. The minimum and the tidal swing use 32 complete pairs. All main arms settled under the original stopping test. The table’s complete and settled rows are overlapping checks, not separate samples. The 500 m and 250 m grids cover the same physical configurations. Historical scale distortion and imperfectly specified boundary forcing remain.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-separate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-separate-20261229.json)
