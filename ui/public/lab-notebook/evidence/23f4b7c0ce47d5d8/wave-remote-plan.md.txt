# Can unrelated deep water make the original solver amplify waves?

Registered 29 December 2026 UTC after the [closed-basin experiment](wave-growth-plan.md).
That experiment verified an instability with a halved Courant limit, but
the original 24-by-24 basin was stable at the tested host intervals.
The native limiter sees the deepest water in a whole block. A local mode
in shallower water then experiences a different step partition. This is
a solver check under manufactured conditions with no external observations,
protected intervals, field-data fit or changes in the shared model.

## Fixed comparison

Keep the same 24 by 24 cells, 0.0968 m standing water, 0.1 m spacing,
initial zero velocity and five modes. Append a one-cell gap with no water or
bed to the right. Behind it put one wet cell at rest. Give that cell depth

    H2 = (sqrt(g H) + U)^2 / g .

U indexes the global wave speed change, never an imposed flow. Use 0, 0.13,
0.20 and 0.30 m/s from the Dutch time-step study. The primary case is
0.13, 0.1 s and mode (23,23), a band predicted by the previous independent
wave map. Use all five previous modes at 0.095, 0.100, 0.105 and 0.110 s
host intervals. Use three initial amplitudes (1e−9, 1e−8 and 1e−6 m) in
the primary mode. Test the same unedited kernel, equal step, half limit
and both in guest scratch. Do not change the recurrences to fit the
native output. Cross-check the U=0 primary runs against previous energy
curves. At U=0.13 also test a larger 48 by 48 version with the same
cell size and doubled mode indices to test dependence on reflection
distance and control clock. Keep local wavenumbers fixed. Remove the
extra cell in a direct control at the same resolution.

## Evidence and stopping rules

Use the unchanged [amplitude and water checks](wave-growth-plan.md).
Check relative volume over the main basin separately, zero exchange
with the distant isolated water, positive depths, peak energy gain,
first 20 and 60 cycles, signed mode projections and long-wave crossing
time. Predict from H2 alone in the global cap. Compare all predicted
and observed hundredfold failures including amplitude disagreements.
For upper gain differences beyond 2% note possible nonlinear adaptation
of the Courant limit. An original-solver finding requires hundredfold
growth for the same primary mode at all three amplitudes in both sizes,
no growth above five times initial energy with equal steps or when the
deep cell is removed, and relative closure under 1e−10. Replicate a
positive finding in a minimal executable regression. A failed or
borderline test is diagnostic only. Even a strong finding cannot justify
a Bay physical intervention or deployment.
