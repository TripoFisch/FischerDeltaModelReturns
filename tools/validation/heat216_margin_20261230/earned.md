# Can a site decline to borrow after a history of poor transfers?

Registered 2026-12-30T15:33:25.391118+00:00.

Would a point forecast be more portable if sharing had to help on earlier fully elapsed forecasts before it was allowed?

Regional forcing can be useful in one period and dominated by local releases in another. Learn a bounded response to the already fixed spatial estimate from earlier completed local measurements. Do not change the thermal model or calibrate against later measurements.

Keep the calendar, historical checks, group definitions and gates of the [2024 transfer](transfer.md) instead of the original seven starts. Use only that earlier open 2024 calendar. Test sequential forecast choice on the same development season, not independent transfer. Fix confidence as local and its earlier arithmetic alternative as shared. Use the same implementation for every station and date. Never use an observation with a measured time after the current issue. Receipt times remain unverified.

At each launch, for each thermometer, use the last 28 issuing days whose entire 14-day forecasts ended by the current issue. Require seven distinct previous issues with eligible measured days. Compute their local forecast errors and shared minus local adjustments using daily means on the same accepted hours. Choose the convex mixture minimizing squared error over eligible measured days. Clamp between zero and one. Shrink toward the unshared forecast by multiplying the fitted weight by n divided by n plus fourteen where n is the number of eligible earlier issues. No data means use local. This is the primary. Candidate two uses the same method by first and second week separately. Candidate three learns one response shared within the predefined group instead of learning per-site. Use the same maturity and shrinkage. Compare unweighted and shared forecasts without selecting a switch.

Verify noninterference from later observations by replacing all withheld days on regularly spaced test starts. Apply the earlier transfer gates and include fully matured forecast coverage. Document any harmful stations and months. Repeated daily starts overlap, so counts are not a number of independent tests.

See [shared controls and decision criteria](design.md).
