# Should water heat exchange use the wind relative to a moving tide?

Registered 2026-12-30T16:00:28.795620+00:00.

Do mapped channel directions and predicted water currents produce a measurable improvement in air-water heat transfer when we account for motion on both sides?

When wind and water move in opposite directions their relative speed rises. With a following wind it falls. The timing reverses as the tide turns. An unsigned speed change cannot represent this effect, and reversing the channel direction is a useful negative control.

Use the same seven development replays and all heat, timing and station rules. Use only the already checked center GFS native three-hour directions and vector conventions from the marine-air study. Require verified source file hashes, meteorological units, issue and cycle agreement, and native publication before issue. Retain the existing modeled 10 m wind magnitude at each thermal step. Interpolate the two horizontal components then normalize for direction, leaving the control unchanged outside the native support, at zero direction, or for missing geometry.

Use the channel-average signed end flow divided by cross-sectional area from volume over length. Positive water travels from the registered upstream node to the downstream node. Compute the oriented mean of unit tangents weighted by lengths along the frozen DWR centerline. Apply the root mean square relative speed over bends, whose square equals the sum of the two squared speeds minus twice the product of both speeds and the projected tangent. This averaging is exact for the squared-speed component and approximate for the linear law. Apply the effective speed through both existing exchange laws, retaining the same surface thermal constants, pressure, radiation and starting state. Compare the primary slip to the static solver, to a control with the cross term exactly zero (normal) and to the deliberately reversed direction (backwards).

Do not infer a surface current in dry or unresolved sections. Keep the original wind over sections of area below 1 m², speed above 5 m/s or unknown axis. Report these exclusions, the share of surface-time covered, and wind RMS change. Require 95% modeled area-time coverage across eligible native times. In addition to the shared tests, claim directional evidence only if the primary beats both directional controls on solver and point error. Check analytic wind limits, duplicated forcing, no update beyond native time, conservation, station and regional signs. No new station measurements or holdouts. Wind speed over resolving land and direction along a surface streak remain unmeasured.

See [shared controls and decision criteria](design.md).
