# How large a gauge error could hide the gain from the new weather?

Registered 2026-12-30T18:53:25.385636+00:00.

Can the smaller squared errors of the serial air forecast survive uncertain readings shared between consecutive changes?

The general uncertainty calculation compares the earlier pair with the original. The serial air calculation separately improves levels and daily changes. Establish sensitivity of that improvement before attributing the change to physics.

Use only the predeclared serial-air mean and prior two-weather paired forecasts. Verify the previous complete scores for levels and changes first. Apply the same bounded-error identity as in changebound, accounting for overlap of consecutive differences. Compare fixed station offsets, independent station-day errors and single-reading errors at hypothetical limits of 0.05 and 0.10°C. Evaluate both reporting delays, the six, ten, complete five and each new site. Check whether the worst admissible sign combination can reverse the equal-launch mean squared comparison. These scenarios affect verification only. No gauge screening, timing adjustment or field accuracy assumption.

See [shared controls and decision criteria](design.md).
