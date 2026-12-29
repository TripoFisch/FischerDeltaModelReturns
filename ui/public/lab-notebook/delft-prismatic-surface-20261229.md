# Could depth-dependent turbulent mixing help the tide move the salt front?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-surface-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Changing the distribution of mixing over depth improved one salt limit at a time.

## Question

A uniform viscosity profile can mix the bottom layer too vigorously or miss rapid exchange at mid-depth.

## Method

Use a parabolic prior mixing shape proportional to depth fraction times one minus that fraction, normalized to preserve the discrete interior average of the unstratified reference. Preserve the bed condition, mixing floors and Richardson reduction. Contrast applying it to both momentum and scalar transport with applying it only to salt. Repeat on the previously fixed momentum and material variants. Report each setting separately.

## Measured

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

## Results

With motion held at its original form, a parabolic scalar mixing profile reduced mean maximum error from 1.96 to 1.89 km at 500 m and 1.94 to 1.92 at 250 m. Swing error rose to 2.97 and 3.18 respectively. Only three measured swings improved at either spacing.

Using that profile for momentum and salt together gave maximum errors of 3.29 and 3.23. In the moving calculation the same profile reached 2.27 and 2.37, better than the corresponding material controls, yet worse than the original reference.

The moving joint profile improved the finer-grid minimum from 3.60 to 3.11 and swing from 2.77 to 2.70. It still worsened 21 of 35 maxima or left them unchanged.

## Physics

The prior shape has the same discrete mean across interior interfaces. Changing vertical distribution changes the evolving shear and density feedback even with the mean held.

## Prediction

No profile simultaneously improved maximum and swing relative to the original reference on both grids.

## Decision

Reject a blanket parabolic profile. Keep the scalar-only variant as a counterexample to judging by maximum distance alone.

## Limitations

Mean absolute distance errors in prototype kilometres. The maximum uses 35 distinct measured configurations. The minimum and the tidal swing use 32 complete pairs. All main arms settled under the original stopping test. The table’s complete and settled rows are overlapping checks, not separate samples. The 500 m and 250 m grids cover the same physical configurations. Historical scale distortion and imperfectly specified boundary forcing remain.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-surface-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-surface-20261229.json)
