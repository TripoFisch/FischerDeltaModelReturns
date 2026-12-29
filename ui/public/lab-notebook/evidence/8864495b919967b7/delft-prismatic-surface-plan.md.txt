# Could depth-dependent turbulent mixing help the tide move the salt front?

Registered December 29, 2026 UTC before evaluation.

A uniform viscosity profile can mix the bottom layer too vigorously or miss rapid exchange at mid-depth.

Use a parabolic prior mixing shape proportional to depth fraction times one minus that fraction, normalized to preserve the discrete interior average of the unstratified reference. Preserve the bed condition, mixing floors and Richardson reduction. Contrast applying it to both momentum and scalar transport with applying it only to salt. Repeat on the previously fixed momentum and material variants. Report each setting separately.

Reuse the exact Delft flow arrays, scaling, eight equal-height layers, held ocean concentration, 160 cycle cap and minmod tracer scheme of momentum arm 6. Compare all 35 distinct configurations, the 32 paired limits separately and settled-only pairs. Report failures, error in maximum and minimum intrusion and swing, volume and salt residual, positivity and convergence. Require better maximum and swing together on both 500 and 250 m where complete, no meaningful deterioration of the minimum, comparable settled support, face flow mismatch under 1e-7 and mass mismatch under 1e-5. Also check zero ocean salt and zero density contrast and preserve the original calculation with advection off. Distinguish refinements on a subset. No application to the Bay without separate corroboration.

Measured end points in the Rigter Delft flume compilation in Daniëls, not new independent observations. Prescribed water, density forcing, scaled model, no unobserved reference velocity. Signed sigma increases downward, velocities are positive inland. Separate scaling and numerical diffusion from genuine physical explanation. This exercise is a mechanism test and cannot select Bay parameters.
