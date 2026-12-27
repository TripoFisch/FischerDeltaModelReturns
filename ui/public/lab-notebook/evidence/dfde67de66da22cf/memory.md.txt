# Can a local thermometer improve a two-week Columbia forecast?

Registered December 27, 2026 UTC on 48a71d3e28902bc7a3cc823ea84191e0f7748a43. Only
Longview met the [coverage rule](protocol.md). Test the [Bonneville
temperature memory](../bonneville_20261227/temperature.md) idea using
hourly data, without borrowing temperature from any other instrument.
Use gauge 9440422 only. Compare at the station, not across a reach.
No new fish scoring or operational change.

## Frozen replay

Use 03:00 UTC origins in 2026 on August 1, 4, 7, 10, 13 and 16, and
December 1, 4, 7 and 10. Retain every start, including failures. Each
has 336 hourly targets. Use only unflagged measurements at exact UTC
hours. Download July 25 to August 31 and November 24 to December 25 from
2016 to 2025 for the seasonal curve, plus the preceding July and November
dates required in 2026. Reuse the [saved target data](inventory.json).
Older versions of these observations are unavailable. These are timing
replays on potentially revised readings, assuming a two-hour reporting
delay and independently a six-hour delay. No prospective claim.

Use the last 72 hours ending at the cutoff. Require a latest reading
within two hours of cutoff and at least 58 available hours. The held
control is the latest such reading. For each input hour and target
use the mean for the same UTC month, day and hour in the preceding ten
years. Require at least six years for each calendar hour and record
missing support. Use the calendar alone as a second control. The trial
adds the average measured departure from the calendar for the available
input hours, with exponential decay over 14 days from the last reading.
Freeze the formula, inputs and lead windows before scoring. No current
year values after cutoff in either forecast. Do not infer a missing
hour from adjoining weather or tide.

For each season and issue-delay rule, require three or more starts with
at least 80% of scheduled pairs in every day. Report the matched RMSE,
bias, signed 10th–90th percentiles and range of start errors by forecast
day and days 1, 2–3, 4–7 and 8–14. Show measured-versus-predicted counts
for the three existing fall Chinook temperature bands at 18 and 20.5 °C,
as a check on water conditions only. Require at least 5% lower RMSE than
both controls in days 1–3 and 8–14 and no band over 5% worse than either
in either season or age test. Do not average away missing seasons or bad
starts. Passing permits a prospective thermometer test only.
