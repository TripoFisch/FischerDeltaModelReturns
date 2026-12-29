# Can near-bed shear follow the actual velocity of the bottom layer?

Registered December 29, 2026 UTC before evaluation.

Stress controlled only by depth-mean speed can vanish while the near-bed flow is still moving in the opposite direction.

Drive the original mixing-time relaxation with the absolute previous bottom-layer velocity scaled by its mean unstratified parabolic shape factor. Use a bounded alternative that takes the quadratic mean of the unscaled bed and bulk speed instead. Keep the density closure and outer salt concentration fixed. Run with and without material acceleration. A moving no-slip wall is not imposed.

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.
