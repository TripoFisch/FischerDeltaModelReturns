# Was two-week forecast weather available for the Venice survey dates?

December 27, 2026 UTC, `22d54cfc9ffc6381be1101120cd405f5f053aca3` after the [probe comparison](pairs.md).
We know site differences. We have not checked weather availability
or errors on these dates. Use only the fixed ARPAV survey sample,
2018–22 to fit a seasonal water cycle and 2024–25 for checking it.
Reserve 2023 from fitting. The training files show September 2023
modification times. No 2026 data. Forecast testing needs a new plan.

Freeze sites with at least 12 selected shallow dates in 2018–22,
three or more different years and every quarter represented. For
every quarter of 2024 and 2025 choose the two dates with the most
of those sites represented, breaking ties by earliest date. Require
three or more sites that day. Select only on availability. Do not
adjust dates to weather availability, quality or outcome. Publish all
selected dates, number of temperature observations, controls and
omissions. For a held-reading comparison use only the last earlier
observation from an entire annual file whose recorded modification
time predates the simulation start. Treat this as a conservative
archive proxy for a last reading, not an actual operational feed.
No comparison to another water forecast without independently
verified depth, site, target and issue. Weather is an input.

For each target date D and lead L of 1 through 14, set the cutoff
at 21 UTC on D minus L days, before the target civil date in Venice.
Extract only the [NOAA GEFS control](https://registry.opendata.aws/noaa-gefs/)
issued at 12 UTC that same origin date. Use the four 2 m air
temperatures valid at 18 UTC on D minus one day and at 00, 06 and
12 UTC on D, forecast hours 24L−18, 24L−12, 24L−6, 24L. Use a
single grid point 45.5° N, 12.5° E over the northern lagoon region
as a regional forcing proxy. Verify archive message and index
modification times, byte ranges, hashes, issue, lead, field, grid
coordinates and units. Require both last modification times on or
after issue and no later than cutoff. Do not use new weather analyses,
measured future air or extrapolation. The recorded forecast target
is a survey date, not a UTC daily water average or known exact lead
to each sample.

Only dates with all four forecasts at all 14 leads may enter an
error comparison. Require at least eight dates across both years,
all four quarters across those dates, three dates per year and 40
paired site observations. If the first date has no retrievable data,
stop downloads and diagnose. If support passes, register the thermal
calculation independently before scoring. Do not change any active
forecast or declare a prediction win from availability.
