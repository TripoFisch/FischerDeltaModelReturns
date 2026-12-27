# Forecast weather and Chinook habitat at Longview

**The weather forecast made the second week worse.** With a two-hour
reporting delay, adding forecast air temperature increased water
temperature error from 0.69 to 0.94 °C over days 8–14. Holding the
latest reading gave 1.24 °C. On day 14 alone the corresponding errors
were 0.64, 1.00 and 1.56 °C. The strongest comparison in this sample
was the seasonal water pattern adjusted for recent river conditions.
Keep the operational model unchanged.

These are four studies registered on December 27, 2026 UTC at
`c06ce12d3a7f62bdaaf8f634cac55d2d48cf6eeb`. Sturgeon has no issued water temperature
series at this site. The local calculations are historical replays.
NOAA's weather and water forecasts were actually issued. Water observations
come from today's archive with assumed delays. This distinction matters
even when the local calculation comes closer. See the [earlier
thermometer tests](../columbia_thermal_20261227/README.md).

## Was two-week weather available?

Yes. We checked the [NOAA GEFS archive](https://registry.opendata.aws/noaa-gefs/)
at the [NOAA Longview gauge](https://tidesandcurrents.noaa.gov/stationhome.html?id=9440422).
The [source plan](protocol.md) set twelve starts at 03 UTC on the first,
seventh and thirteenth of March, May, July and October 2026. The first
two months were outside the earlier seasonal check. July and October
overlap earlier temperature studies.

For every start we recovered the complete 12 UTC control run from the
previous day. The 708 indexed temperature messages and their source
indexes were last modified at least nine hours before the relevant
water cycle. That verifies historical availability at source, without
claiming local receipt at the time. The [inputs and receipts](inputs.json)
record original weather issue, modification time, grid, file offsets,
hashes, thermometer hours and NOAA water profiles. We used a single
weather member, so the spread below describes historical water errors.

## What was compared?

The [heating plan](heating.md) fixed four alternatives. A hold repeats the
last thermometer value. The calendar uses the corresponding hour in the
preceding ten years. Memory adjusts the calendar for the mean departure
over the latest 72 hours. That adjustment fades with a 14-day time
constant. The weather trial adds heating or cooling from the forecast
air departure from [Longview's daily normals](https://www.ncei.noaa.gov/data/normals-daily/1991-2020/access/USC00454769.csv)
using a single mixed water column. Its sensitivity and depth are assumptions.
The [general linear heat budget](https://hess.copernicus.org/articles/22/2343/2018/)
does not establish the local heat flux. Rain, radiation, evaporation and
upstream temperatures are not resolved separately in this trial.

All errors in the tables are root mean square errors in °C. This measure
penalizes larger misses more. Smaller is better. The combined rows give
each matched hour the same weight. They summarize the sample and do not
override any individual season or delay gate.

| Window | Assumed delay | Pairs | Hold | Calendar | Memory | Weather | NOAA water |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched first 72 hours | 2 h | 825 | 0.450 | 0.847 | 0.505 | 0.456 | 1.724 |
| Matched first 72 hours | 6 h | 825 | 0.413 | 0.847 | 0.520 | 0.457 | 1.724 |
| Days 8–14 | 2 h | 2,016 | 1.235 | 0.873 | 0.686 | 0.942 | N/A |
| Days 8–14 | 6 h | 2,016 | 1.359 | 0.873 | 0.689 | 0.937 | N/A |
| Day 14 | 2 h | 288 | 1.558 | 0.799 | 0.641 | 1.000 | N/A |
| Day 14 | 6 h | 288 | 1.663 | 0.799 | 0.645 | 0.997 | N/A |

The 12 starts had 4,032 hourly targets per delay. Overlaps leave
1,824 distinct hours in week two. Both delays reuse the same targets.
NOAA's [SSCOFS](https://tidesandcurrents.noaa.gov/ofs/publications/noaa_70292_DS1.pdf)
covers 72 hours. Only measured hours strictly after the station file's
modification time enter the head-to-head test. The [depth method](../columbia_thermal_20261227/official.md)
uses the nominal immersion of 3.004 m. Its lower error bound lets the
comparison choose the most favorable depth separately each hour after
seeing the reading. The weather trial had smaller matched RMSE even
against that bound in all four months for both delays. Holding the last
reading was also closer than NOAA. The three-day result gives no
operational Sturgeon win or evidence about other gauges.

### Where was the second week off?

The table shows the two-hour case. The middle 80% runs from the 10th
to the 90th percentile of forecast minus observation. Negative means
too cold. The six-hour case gave the same direction of change in every
month. Each row covers three starts and 504 hourly pairs.

| Month | Memory error | Weather error | Memory middle 80% | Weather middle 80% |
| --- | ---: | ---: | ---: | ---: |
| March | 0.535 | 1.005 | −0.88 to +0.10 | −1.75 to +0.04 |
| May | 0.884 | 1.147 | −1.31 to +0.30 | −1.96 to −0.02 |
| July | 0.369 | 0.521 | −0.51 to +0.46 | −0.87 to +0.20 |
| October | 0.824 | 0.975 | −1.31 to −0.12 | −1.39 to −0.45 |

Only October had a narrower range. Even there the average cold bias
grew from 0.70 to 0.90 °C. [Every day and decision check](scores.json)
includes RMSE, signed bias, spread, counts, band errors, start support
and the effects of varying depth for the competitor.

## Is the forecast air too cold?

The water gauge has no air sensor in its inventory. We checked routine
[airport observations](https://mesonet.agron.iastate.edu/request/download.phtml?network=WA_ASOS)
at [Kelso](https://www.ncei.noaa.gov/cdo-web/datasets/LCD/stations/WBAN%3A24223/detail),
4.45 km away. We interpolated the forecast to the actual report minute
within 15 minutes of each hour. We used the airport readings only for
verification. The [air test](airport.md) found the grid cooler in every
group. The second-week average differences were −2.21 °C in March,
−1.94 in May, −1.03 in July and −0.70 in October. July had short gaps
that left fewer than 20 reports on at least one day in each start.
Only March and May met both the magnitude and coverage rules. Three
months were required. Avoid fitting a correction from this sample.
See the [counts, signed ranges and air errors](airport.json). A
half-degree weather cell, the airport and the river have different
surroundings. The test cannot separate those effects from weather error.

## Would the habitat classification improve?

The [daily study](habitat.md) used the actual [fall Chinook temperature
multiplier](../../../regions/columbia/fishing.toml) at 18 and 20.5 °C.
It describes one component of habitat. It cannot locate fish, forecast
catches or measure fish passage. On July 2026 hourly targets with the
two-hour delay, weather reduced wrong categories from 193 to 144.
Applying the rule to daily means gave a smaller difference. These are
incorrect categories out of 39 forecast dates per row. The same date
can appear at more than one lead. We removed partial dates at both
ends of each run, leaving the next 13 complete UTC dates.

| Month and year | Hold | Calendar | Memory | Weather |
| --- | ---: | ---: | ---: | ---: |
| July 2026 | 7 | 8 | 10 | 8 |
| October 2026 | 16 | 10 | 10 | 10 |
| July 2023 | 9 | 23 | 7 | 9 |
| October 2023 | 0 | 0 | 0 | 0 |

The July advantage over memory reversed in the [earlier replay](earlier.json).
The six-hour check tied memory in July 2023. None of the windows had
enough distinct dates on both sides of both cutoffs. With no crossings,
a perfect October 2023 classification says little. On six complete
NOAA dates per 2026 month, the weather method missed one July date
against two for NOAA. Both missed two October dates. SSCOFS was
[introduced in September 2024](https://tidesandcurrents.noaa.gov/ofs/creofs/creofs_info.html).
The 2023 SSCOFS comparison is N/A. CREOFS was a different product.
The [daily results](daily.json) include false alarms and missed warm
days at both thresholds. Keep the heat trial out of the habitat model.

## Reproduction

From this directory use Python 3.11+ with the repository Python modules
and NumPy. The two commands below use committed inputs only and check
the saved results. The [offline tests](../../../python/tests/test_longview_weather.py)
also exercise message checks, cuts in available history, independent
verification clocks, integration, calendar boundaries and sparse dates.

```sh
python longview_air.py
python daily_habitat.py
```

For raw extraction, use requests, h5py and Rasterio with GDAL GRIB
support (tested with Rasterio 1.5.2). WATER and EARLY are separate
private folders. PREVIOUS contains the prior Columbia captures under
`changes` and `extra`. AIR and NORMALS contain the airport and NCEI
observations and reference. Retain the received files by name and
`fetch.jsonl` records with the filename as `name` alongside each saved
receipt. Archive URLs and metadata can change. The two capture commands
fetch only the selected GEFS byte ranges, keeping existing receipts.
Use fresh result paths in a separate copy for a new capture. Receipt
timestamps differ on later downloads.

```sh
python air_archive.py WATER
python air_archive.py EARLY --year 2023
python weather_inputs.py WATER PREVIOUS
python longview_air.py --normals NORMALS
python airport_check.py AIR
python daily_habitat.py --archive EARLY PREVIOUS
```
