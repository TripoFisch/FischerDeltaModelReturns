# Does the time-step change transfer to a measured Dutch bend?

Registered 29 December 2026 UTC after a [manufactured instability](wave-remote-plan.md).
Use the separate, previously frozen [Delft experiment](delft-evidence.md).
The bank and centerline elevations are known. Do not adjust parameters
to any of them. The pressure test uses all seven cross sections and 21
reported elevations, including weak and axis-overlapped points. No
development dates, forecast inputs, new images or protected field data.

## Geometry and controls

Use the original explicit shallow grid, the equal-step proposal and
the original semi-implicit mode on the same 180° rectangular bend.
Keep the horizontal bed, 3.4 and 5.1 m radii and 6 m legs from the
primary source. Cell centers in water remain active. Include the full
physical legs to the nearest cell, and record differences from 6 m.
Use a 0.10 m mesh, independent 0.17 m mesh and, budget permitting,
0.085 m. Include a 0.05 m reference for a selected stability comparison
only if cost permits. Keep the center of curvature on a cell edge and
each leg straight. Approximation by rectangular steps can produce
unphysical bank drag. This is a hypothesis to test, not a calibration
parameter. Keep the entire discharge 0.189 m³/s at the entry, ramped
linearly for 30 s from rest. Use an imposed 0.18 m free surface at the
outlet. Use constant n = 0.011 s m^(−1/3), a smooth laboratory-channel
assumption, and repeat critical cases at 0.009 and 0.013. The turn
flow has neither artificial forcing nor a preferred sign.

Track surface and velocity at 0.10 m inward from each physical bank
and on center. For the previous locations use distance-weighted
bilinear interpolation on the wet centers, even on both legs. Where
a stencil has no support, report missing data. Preserve all inlet
and outlet fluxes and count any reverse exchange. Monitor mass closure,
minimum water depth, acceleration of outlet flow and stage spread,
flow steering and peak velocity, wall clock and CPU usage separately.
Keep raw signed pressure differences, slope and local drift. Compare
RMSE of all 21 absolute levels, each bank, centerline and outer minus
inner after matching the seven sections. Report within graphical
uncertainty and without the uncertain outer point. Compare the
previous analytical pressure predictor separately.

## Timing and decision

Hold the laboratory host interval at 0.100 s and halve it twice and
then a third time where needed. Primary time reference is the
smallest step at which neither explicit mode subdivides on the
primary mesh. Also test 0.200 s. Use 240 s and average the last
40 s, retaining snapshots and last-quarter variation. Check still
water and compare a paired semi-implicit run with each code base at
0.10 s. Use at least two paired cost checks, rotate execution order
and use integrated CPU time per simulated second rather than
wall-clock speed alone. For coarse and finer meshes include both
0.100 and 0.025 s. For the roughness challenge compare both explicit
kernels at 0.100 s. Do not run additional refinements to rescue a
failed mechanism.

Require identical still water, identical semi-implicit outputs and
identity at a shared no-subdivision time step. Report any numerical
failure immediately. Stop an unphysical calculation if depths or
velocities are nonfinite, speed exceeds 10 m/s, the selected channel
dries out or water exceeds one metre. Keep failures as observations.
Require positive water and volume imbalance below one part per million
of total exchange. Treat pressure results as credible quantitative
validation only if outlet mean is within 2% of input, last-window
elevation swing under 1 mm at each of the 21 sites, no persistent
reversal at the outlet, pressure agreement within 1 mm RMSE, and
nearest two refinements within 0.25 mm. For a time-step improvement
claim require lower time sensitivity for the changed method, no
additional safety failures and cost within 1.25 times the original
under paired comparable conditions. If a mode is unstable no direct
performance ratio follows. Withhold all production judgments. A
portable numerical guard and laboratory predictive accuracy are
different questions.
