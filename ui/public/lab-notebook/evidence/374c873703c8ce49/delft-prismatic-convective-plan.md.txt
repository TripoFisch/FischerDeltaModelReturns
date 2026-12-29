# What if the moving salt front also transports the shear that helps drive it?

Registered December 29, 2026 UTC before evaluation.

At the nose of a salt wedge the previous momentum model accelerates each vertical profile in place. A parcel reaching that section has a velocity history elsewhere.

Use a backward characteristic step on last-step layer velocity before the original implicit vertical solve. Use horizontal layer speed and vertical relative speed integrated from continuity in normalized depth with no transport through bed or free surface. Interpolate linearly over adjacent sections and layers, clamp at boundaries, then apply the same prescribed-discharge constraint. Never change the tracer equation. Compare against a recompiled original.

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.
