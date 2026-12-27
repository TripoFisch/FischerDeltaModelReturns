# Could real forecast weather support a two-week river temperature trial?

Registered December 27, 2026 UTC, revision c06ce12d3a7f62bdaaf8f634cac55d2d48cf6eeb.
The [Longview observations](../columbia_thermal_20261227/README.md)
show a gap in the water conditions needed to describe Columbia Chinook
habitat. The trial with a seasonal curve missed warming events. The next
question is whether we can reconstruct issued weather, original model
guidance and target coverage before testing a weather-dependent model.
No water or weather scores, parameter choices from outcomes, fish counts
or operational changes in this study.

## Fixed inventory

Use NOAA Longview 9440422 exclusively. Keep 03 UTC starts on the 1st,
7th and 13th of March, May, July and October 2026, including 336 hourly
targets at each. These span several stages of the seasonal cycle.
March and May were outside the earlier summer and autumn check. July
and October overlap some previously inspected temperature periods. Keep
these groups distinct. Do not replace sparse months. Read the NOAA
CO-OPS hourly water thermometer at exact UTC hours, in metric units with
all flags clear. Capture the three preceding days plus six hours needed
for timing controls. Reuse earlier checksummed gauge downloads if fully
covering a window. Retrieve equivalent intervals for calendar reference
years 2016–25 as needed. Check availability of North American air
observations at the gauge for comparison with forecast weather if useful.
Keep published observation revisions separate from first delivery times.

Use the public NOAA Global Ensemble Forecast System (GEFS) half-degree
control run at 12 UTC the day before each origin. One member permits a
deterministic check, not an ensemble uncertainty claim. Extract the
instantaneous 2-metre air temperature by 6-hour steps from lead 6
through 354 hours for the local gauge by bilinear interpolation of
the four surrounding grid cells. Check the original indexed GRIB2
message, offsets, member, units, times, grid and geography. Both the
index and data must carry a source modification time no later than
the water forecast origin. Store receipts, hashes and original messages
privately. Report missing or late records. Never backfill a failed
cycle with a later one, and allow only complete weather cycles.

Check issued 03 UTC NOAA SSCOFS station forecasts on the same dates.
Require the [existing profile method](../columbia_thermal_20261227/official.md)
including station identity and nominal sensor immersion. Only targets
after the file timestamp can count. Other times are N/A. If an archive is
missing or incompatible, check the agency's equivalent source for the
same issue only. Retain failed coverage, and document any unresolved
timing or retrieval uncertainty. An archive timestamp does not establish
historical local use. The experiment must remain a historical replay.
Protect all existing seals and the 2026 fish holdout.

## Gate for further work

Require two complete GEFS cycles or more in at least two distinct months
with 80% or more of water observations in each lead day and, for the
matched official comparison, at least 80% of delivery-eligible hours
each day through 72 hours. Report all twelve starts and counts. Require
a new protocol before looking at differences in forecast accuracy, with
separate holding, calendar and water controls. Limit any later conclusion
to the seasons supported by evidence.
