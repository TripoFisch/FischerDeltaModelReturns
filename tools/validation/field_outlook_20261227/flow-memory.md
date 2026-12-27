# River forecast after the last reading · December 27 UTC

Test a physical limitation of carrying a constant upstream flow forward.
The controls are the actual issued discharge and the stored last reading.
A single candidate carries recent rising or falling flow briefly forward
at the gauge. Use all four complete USGS locations on the Willamette,
Passaic and Green in the original [river study](protocol.md). No tidal
stations, revised history, weather observed after issue or knowledge of
future operating decisions. Save the count of missing inputs.

Use the same publication checks, archive window, first eligible UTC issue
per date and 14-day completeness rules as the parent. Verify the history
digest, time of measurements and store write times from the archived
snapshots. Take the median over the last three hours minus the median
over the preceding three hours divided by three. At lead h hours from
origin add this slope times 12 × (1 − exp(−h/12)) × exp(−h/48) to the
issued flow. Limit this adjustment to half the last measured flow either
way and enforce nonnegative flow. Keep original output when either
three-hour bin is missing. This tests short hydrologic memory, without
extrapolating a storm for two weeks.

Compare RMSE by site and days 1, 2–5, 6–10, 11–14. Keep the final third
of issue dates per site (round up) separate. Dates overlap. The parent
audit saw the issued errors. These are screening checks. Require at least
three issue dates in both earlier and later groups per site for a site to
qualify. Keep the others visible as diagnostics. Advance to prospective
testing only if at least two rivers qualify and the majority of qualifying
sites improve on both controls by at least 5% in each of days 1 and 2–5,
on both splits, with no station-band loss above 5% relative to the issued
model. No operational promotion from these replays.
