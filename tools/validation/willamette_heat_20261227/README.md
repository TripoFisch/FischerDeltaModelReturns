# Temperature observations at the Morrison Bridge in Portland

Registered in [the study plan](protocol.md) on 27 December 2026 UTC
at `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`. This study checks
whether we can fairly test a local water temperature forecast.
It leaves Newberg, Willamette Falls and the Columbia River separate.

## What can we compare at this location?

[USGS 14211720](https://waterdata.usgs.gov/monitoring-location/USGS-14211720/)
is on the tidal Willamette, 34 m from Sturgeon's Milwaukie–Multnomah
channel line. The listed 1.55 feet relative to NGVD 1929 describes
the gauge elevation. We could not verify the thermometer depth
from it. The [Morrison Bridge account](https://www.usgs.gov/centers/oregon-water-science-center/science/super-monitor-tracking-willamette-river-water-quality)
describes 15-minute monitoring. The actual December temperature file
usually reported every 30 minutes. We take only exact clock hours.

NOAA's [Portland forecast](https://api.water.noaa.gov/nwps/v1/gauges/PRTO3/stageflow/forecast)
provides stage and flow. The [station check](site.json) found
SSCOFS point `wrap` 259 m away on August 1 and December 1 at 03 UTC.
Its model depth was 8.36 m. It passed the distance check.
Without a verified instrument depth we cannot identify a matching
vertical layer. A direct temperature comparison is N/A.

## Why did we miss 33 recorded hours?

The [regional comparison](../auburn_temperature_20261227/README.md)
found 599 exact agency hours and 567 stored for December 1–25.
Only 566 were common. The local store had one extra reading on
December 7 at 20 UTC. All 33 agency-only hours fell between December
12 at 00 UTC and December 14 at 13 UTC. All 33 versions had the
same revision time on December 16 at 15:40:26 UTC after rounding
up to seconds. By then a later reading had already reached the
model after every gap.

The [fetch logic](../../../python/fdmr_runner/fetch.py) can advance
from the latest timestamp, leaving gaps behind. The
[store](../../../python/fdmr_store/__init__.py) replaces retrieval
times when it reads an observation again. These are the last stored
versions. Neither source tells us when the first version arrived.
We cannot tell which gaps came from delayed publication or missed
fetches. We made no backfill or change to issued forecasts.


## Are there enough starts to score a forecast?

**We can see the following two weeks for all 35 dates. We can
reconstruct the starting temperatures for only six.** Agency
records now contain 104,764 eligible exact hourly temperatures
between January 2015 and December 25, 2026. That includes 102,864
approved readings and 1,900 provisional ones. We excluded 104,763
off-hour samples. Most earlier 2026 temperatures are recorded as
revised after the day we would have needed them.

At each 00 UTC start we checked the previous 72 hours with two
and six hours of reporting delay. We required 58 readings in the
correct versions and a last one within two hours of each cutoff.
Each future day needed 20 good hourly readings. These clocks refer
to the times on the source files. They cannot tell us how soon the
previous version reached an operator.

| 2026 starts | Planned | Complete next 14 days | Starting history at both delays | Also matched weather and 24-hour change |
|---|---:|---:|---:|---:|
| January–March | 9 | 9 | 0 | 0 |
| April–June | 9 | 9 | 0 | 0 |
| July–September | 9 | 9 | 0 | 0 |
| October–December | 8 | 8 | 6 | 6 |

October 8 had 72 observations in the previous window but only six
qualifying versions with a two-hour delay and two with a six-hour
delay. The six usable starts were October 15, November 1, 8 and 15,
and December 1 and 8. The [complete timing checks](clocks.json) also
show nine eligible calendar years from 2015 through 2023. For 2024
only 1,051 of 8,744 hourly readings were in a version dated by
January 1, 2026. For 2025 none of 8,707 qualified.

The annual test needed 24 starts with four in each quarter. The
separate [weather transfer](../morgan_heat_20261227/weather.md)
needed 18 of the 25 possible starts with four in each represented
quarter and at least six 2015–21 training years. All seven earlier
training years passed. Both tests fell short on starts. **Stop here.**
We did not read forecast grid values, score a held thermometer,
estimate Chinook habitat or change the live model. A future test
needs to save each measurement version as it arrives.

## Reproduce

Use the project Python dependencies with h5py. From this directory run

```sh
python -B portland.py "$PORTLAND" "$REGIONAL" "$COAST"
```

PORTLAND contains the two metadata files and the quarterly USGS
downloads with a line per original receipt in `fetch.jsonl`.
Use the filename in `name` and preserve the source URL, digest,
modification and retrieval times. Refer to the [water observations](temperatures.json)
and [metadata](site.json). REGIONAL is the [earlier agency capture](../auburn_temperature_20261227/regional.json)
with its original `fetch.jsonl`. COAST contains the earlier
SSCOFS netCDF files and `netcdf.jsonl` from the
[Longview source check](../columbia_thermal_20261227/README.md).
The extractor checks all 1,199 times and flags in the overlap
and all 599 eligible hourly temperatures and revision timestamps.

The [read-only timing query](portland_timing.py) takes the path to
the original database snapshot. The study uses its [saved hours](timing.json)
for the [timing comparison](mismatch.json). The stored series and
current agency files can both change. The [offline tests](../../../python/tests/test_willamette_heat.py)
verify clock arithmetic, data quality and coverage using the attached
evidence. The time of the last modification cannot prove when a
reading was first seen. No current reading enters an earlier forecast.
