# Does a regional forecast of wind direction transfer to the moving-water heat calculation?

Registered 2026-12-30T16:15:58.154512+00:00.

With modeled current and the common wind speed held fixed, does spatial interpolation of pre-issue wind vectors improve the direction correction across Delta channels?

The four weather stations have weak coverage, especially inland. They suggest that local forecast directions could improve on the center. A direct water calculation can test this without giving post-issue measured winds to the solver.

Retain the [relative wind treatment](slip.md), unsupported cases and numerical guards, with the same full-reach area and average current. Change only forecast direction. Reconstruct the four distinct native grid cells behind the five time series of the [atmosphere test](windfield.md), deduplicating the western grid cell. For each channel take the midpoint along its mapped DWR line, after projection to UTM 10N. At each verified wind time linearly interpolate the two velocity components in time. Combine the spatial values using inverse squared distance at the channel midpoint. Resolve a coincident point exactly, using no tunable bandwidth. Use only the direction of the resulting vector, with the old speed. Retain prior no-change rules for absent geometry, unresolvable directions and clocks outside native forecasts. Compare to the archived central vector, nearest-grid direction and uniform unweighted mean of the four vectors. Report coverage, angular differences and wind speed differences relative to the unmoving-water solver. Require the primary to beat all three comparisons at both temperature levels, both late-period and earlier safeguards and both regional directions. Gauge measurements are exclusively verification. No claim of representative spatial weather from coverage at one western site.

See [shared controls and decision criteria](design.md).
