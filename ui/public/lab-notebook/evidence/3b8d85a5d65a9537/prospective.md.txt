# Can forecast weather improve Delta temperature over the next two weeks?

Logged 27 December 2026 UTC on 655be17056a5ff3effa822545798df178f2385a2.
The [availability check](protocol.md) found no intact historical start.
Capture once for a forward test at **09:00 UTC on 27 December**, before
the forecast begins. Never reconstruct a failed capture with later data.
This is a private point prediction at actual water thermometers. No changes
to issued fields, operating settings, fishing rules or public scorecards.

## One origin

Take one fresh immutable snapshot of the same permitted water sites and
central Delta weather cell using the read-only inventory program, with
the cutoff advanced to 09:00. Use only readings already written when
captured and measured no later than capture. Do not read Martinez or any
future temperatures. Use all six comparison gauges with unchanged
eligibility (20 of the previous 25 hourly bins and last age at most two
hours). Show all five permitted river inputs separately as diagnostics.
Require four eligible comparison gauges. With fewer, keep any available
private forecasts solely to test the process. If all are absent or the
weather does not cover at least the next 120 complete hours, stop.

For solar radiation, air temperature, dew point, wind and cloud use
the single newest captured NWS issue at MTR/116,114 with valid hours
starting at 09:00. Require issue time at or before receipt. Use the
uninterrupted forecast, then repeat its final 24 hours to the end.
Show exactly where the forecast ends. A repeated day is an assumption.
Never substitute target weather. Record times, source and forecast
checksums, eligibility, native horizon and the number of targets.

## Fixed forecast and controls

Produce one forecast curve per eligible site from hour 1 to 336. Use
the project's [river heat calculation](../../../python/fdmr_plugins/river_routing/heat.py)
for sunlight at the hourly midpoint (38.05 N, 121.6 W, elevation 1.524 m)
and net flux. Start from the most recent temperature. For each hour add
the surface heat divided by the heat capacity of a 5 m mixed column,
and relax toward the prior 25-hour mean with a 5-day time constant, using
a forward Euler step. These are fixed exploratory parameters representing
thermal mass and water exchange. Neither is measured channel geometry.
Weight each occupied hour equally in the 25-hour mean. No fit or site
correction. Compare with holding the last measurement and with holding
the 25-hour mean.

Seal the file before 09:00 UTC. After 12 January 2027 UTC only, compare
each series with exact whole-hour measurements at the same CDEC site,
in degrees C, using identical times for each prediction and control.
Report coverage, RMSE, bias, median and 90th percentile absolute misses,
per day and by lead bands 1, 2–5, 6–10 and 11–14. Separate the native
weather period and continuation. Require at least 80% coverage in every
band with observations every day, and at least four eligible check sites.
For a further multi-season trial require median station RMSE at least
5% below each control in days 2–5, 6–10 and 11–14, and no check site
worse by more than 5% against either control in any band. Report all
losses and incomplete sites. No matched competitor has been identified.
One winter start cannot establish a habitat field or fishing skill.
Do not promote the result.
