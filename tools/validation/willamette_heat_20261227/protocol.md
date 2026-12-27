# What water temperatures were available to predict the lower Willamette?

Registered December 27 UTC at `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`.
The [nine-region check](../auburn_temperature_20261227/README.md)
found USGS 14211720 at Portland had 599 hourly readings in the
December 1–25 agency file and 567 in the local store. Only 566 were
in both. The earlier weather test at Longview concerned different
water. Identify which dates would allow a fair temperature forecast
at Portland. No substitution for Newberg, Willamette Falls or
the Columbia. Do not read observations beyond December 25, 2026.

## Instrument and forecast support

Require USGS instantaneous temperature, parameter 00010 and statistic
00011 at this same station. Check the official site, datum and
sensor information, series identifiers, units, duplicate times and
measurement quality. Require one active series. Follow the [Tukwila
rules](../auburn_temperature_20261227/tukwila.md) for quarterly
extracts from January 2015 through December 25, 2026. Require agreement
of overlapping December counts, flags and times with the earlier
sample. Report any changes and stop on ambiguous sources. Retain only
exact UTC hours passing those rules. Identify the nearest tidal reach,
requiring the correct connected channel and a location within 250 m
of the line before any transfer. Report sensor depth limitations.

Audit SSCOFS station positions on the August 1 and December 1 03 UTC
runs. Require the same water within 500 m and a known compatible
depth. Check any local official river forecast for a match by
variable. Do not grade an unmatched model or infer that nobody
issues a forecast. Report holding the thermometer separately in any
subsequent comparison. No scoring in this study.

## Historical coverage

Use all [35 planned starts](../auburn_temperature_20261227/protocol.md)
at 00 UTC in 2026 and both two-hour and six-hour delays, version
dates no later than the start, 58 of 72 preceding hours and a reading
no more than two hours old at each cutoff. Check the 24-hour change.
All 14 target days need at least 20 hourly measurements each.
Require six previous years with at least 80% of hours available
by January 1, 2026 and at least 24 starts with four per quarter for
a full-year study.

For a separate seasonal transfer test, use only the 25 previously
archived [NOAA weather starts](../morgan_heat_20261227/weather.md).
Require 18 starts including at least four each in April–June,
July–September and October–December, both delays, a previous day's
reading at the same hour and at least six qualifying training years
in 2015–21. Specify these requirements now because prior-year
versions can be incomplete. Stop if support is insufficient.
No reading of grid values or water model evaluation in this study.

Investigate the December mismatch using version timestamps, discarded
qualifiers and read-only local timing metadata for only the 600 hours.
Compare earlier and later observations near gaps, how the current
reader advances its query, and whether the evidence proves a cause.
No assumption that a late revision was the first publication.
No backfill, reissue, production store writes or changes to habitat.
Any new forecast, score, reader change or other dates require a new
protocol.
