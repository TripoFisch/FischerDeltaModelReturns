# Would a change in the hourly forecast help the actual daily habitat rule?

Registered December 27, 2026 UTC on c06ce12d3a7f62bdaaf8f634cac55d2d48cf6eeb, after
the [weather trial](heating.md). Hourly temperature bands looked more
promising than the raw temperature errors in July and October 2026.
The fishing model applies bands to a daily mean. A lower hourly count
of wrong categories might provide no daily benefit. Do not change the
model or report catches.

## Replication with a fixed calendar

Keep July and October 2026 as discovery and repeat at Longview in
July and October 2023, using the first, seventh and thirteenth at
03 UTC. These earlier dates had no individual forecast scores in
the preceding hourly season trial. Some of their temperatures served
as calendar history for later years. Call this an earlier replication,
not a pristine holdout. Use only the preceding ten years for each
calendar, 2013–22 in the replication. Use the same GEFS control
issue, geography, archive and publication constraints at the same
relative times, with no substitutes. The 1991–2020 air normal file
predates even the first weather issue. Reuse original receipts, collect
any missing months, and keep the same SSCOFS station and sensor gates
including the published profile range. If the file naming convention
differs, use only the same verified agency product and cycle.

Freeze the [same four methods](heating.md) and both observation delays.
Use all 336 forecast hours but only score complete subsequent UTC dates.
For a 03 UTC cycle these are dates +1 through +13. A date +14 estimate
would lack most of the day. Require at least 20 observed hours in a
date and all 24 forecast hours. Compare means over identical available
observation times within that date. For official comparisons require all
24 forecast hours after the file stamp, within its original horizon.
Use the same observations, no forecast substitution, and no victory
for an absent product.

## Registered test

Apply the [fall Chinook temperature bands](../../../regions/columbia/fishing.toml)
to those daily means using the actual scoring function. Report category
errors and missed and false warm days at both 18 and 20.5 °C. Check
the temperature multiplier only. Keep season, fishing notices and salt
out of the score. Give daily mean temperature error and signed spread,
counts and distinct dates by month, year and delay in dates +1 to +3,
+4 to +7 and +8 to +13. Give a separate simultaneous comparison to
SSCOFS on dates +1 and +2, with depth sensitivity. Show unsupported cases.

Require two starts per month with all 13 dates, and for each year, month
and delay at least three distinct above-threshold and three below-threshold
dates at each cutoff in each window to assess directional performance.
Require fewer wrong categories than each non-weather method with no
increase in either missed or false warm days at either cutoff in every
qualifying group. Require no increase in daily temperature RMSE against
the weather-free memory control. On matched official dates require no
more wrong categories than NOAA and a lower RMSE than even the favorable
profile bound. Missing classes, insufficient days or unsupported periods
are inconclusive. A pass can only support further prospective evaluation,
never changing fish weights, adding a field or overriding a failed hourly
trial. No protected fish outcomes or exploitation of future measurements.
