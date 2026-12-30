# Do better average forecasts predict the strongest temperature change at the right time?

Registered 2026-12-30T19:13:32.903044+00:00.

Does the weather adjustment improve the timing and size of the strongest observed daily warming or cooling in each forecast?

A forecast can get the average temperature right and still miss a rapid transition. A daily change signal may be noisy. Compute differences exactly one day apart at identical clocks, average by occupied hour, then average those hourly changes over each lead day. Timing is evaluated in forecast days, without shifting the predictions.

Require at least 18 distinct matched hours in a day and at least seven such days per forecast. Keep only simultaneous 24-hour pairs. Pick the first largest absolute observed daily change, compare the absolute error of predictions on that day and the sign, and record whether the change was warming or cooling. Separately compare the predicted day of greatest absolute change, its difference in days, the share of cases within one day and the absolute error in peak magnitude. Use the earliest date on ties. Do not claim timing performance for holding, which has no peak. Score absolute errors using the holding baseline, previous single-air and two-weather point methods, mixed-air point and its unadjusted water. Repeat on all eligible events and after requiring at least 0.5 degree Celsius absolute observed change as a sensitivity test, not an instrument claim. Show each group, site, launch and cutoff with exact eligible counts. Use common support, equal site and launch averages, whole-launch sensitivity and omissions. Require improved timing and both peak error measures versus both earlier point controls across both mainstream groups, clocks and subsets for a consistent improvement. Keep this diagnostic and preserve all earlier decisions.

See [shared controls and decision criteria](design.md).
