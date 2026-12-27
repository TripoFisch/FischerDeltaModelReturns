# Could weather forecasts have informed the Morgan City outlooks?

Registered December 27 UTC on `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`.
Use only the 25 April–December [complete water starts](support.json).
We have seen earlier Columbia weather tests and Morgan City gauge
coverage. No weather response or forecast error is tested in this
source check. Keep the public forecasts and model unchanged.

Use the operational NOAA GEFS half-degree low-resolution control
(genuine issued weather, not a retrospective reanalysis) initialized
at 12 UTC on the preceding day, 12 hours before each 00 UTC water
outlook. Check the index and archived byte range for the 2 m air
temperature at every six-hour forecast step from hour 6 through
hour 348 inclusive. Reuse identical indexed files from the
[earlier Longview capture](../longview_weather_20261227/protocol.md)
where the global weather issues overlap. Require all records and
their source modification timestamps at or before the actual
water start. No substitution of later versions or model cycles.

Validate product identity, units, issue and validity times, grid,
source URLs, original bytes and checksums. Interpolate the four
surrounding grid points bilinearly to the USGS gauge coordinates.
Require complete hours at every accepted start, at least 20 of
25 starts and at least five per represented quarter. Report missing
fields and latency. The coarse atmospheric cell cannot establish
the temperature in the channel or at a fishing site.

Seek a reference for daily air temperature departures from the NOAA
1991–2020 station normals in south Louisiana. Use the nearest station
to the gauge within 50 km with all 366 normal dates, a known location,
at least 24 years contributing to every daily mean, standard NOAA
flags and an archive file date before all water origins. Check
stations in order of distance. Record rejected candidates. Do not
derive a reference from later observations or assess effects here.
If support fails reserve any alternative reference for a fresh study.
Register predictors, controls, clocks and pass conditions separately
before testing how temperatures respond.
