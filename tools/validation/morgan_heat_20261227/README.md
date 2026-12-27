# Lower Atchafalaya water temperature at Morgan City

How close can we get to the temperature of the river two weeks out?
On 25 eligible historical starts, using the last reading, recent
change and forecast weather brought the second week's error down
from 2.05 to 0.96 °C. **In July through September, holding the
thermometer steady was better.** We have no qualifying winter quarter
and no matched competing water forecast. Keep the live model unchanged.

The five historical studies and a separate prospective experiment
were registered in sequence on 27 December 2026 UTC. Their starting
revision is `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`. See the
plans below for what was already known at each step. This station
has no operational Sturgeon temperature forecast. The historical
water calculations used issued weather. The winter experiment was
prepared in advance and remains unscored.

## What could we have used at the time?

The [first screen](protocol.md) checked [USGS 07381600](https://waterdata.usgs.gov/monitoring-location/07381600/).
The [archive](temperatures.json) keeps hourly 00010 readings, source
version dates and request hashes. Only 2015–21 had enough usable
observations for training. We excluded versions modified after
January 1, 2026 from training and after each forecast start from
its inputs. Later observations serve only as measurements to check
against. We cannot reconstruct versions that were overwritten or
prove the local time of receipt from a source timestamp.

[All 35 starts](support.json) were at midnight UTC. Thirty-three had
enough measurements over the following two weeks. On January 1 and 8
we lacked prior readings. From January 15 through April 1 the eight
candidate starts had only later revisions in the input windows.
That left 0, 8, 9 and 8 starts by quarter. The year-round test stopped.
The separate [water-only study](memory.md) took every eligible start
from April 8 through December 8, requiring both reporting delays.
Each target was the mean of at least 20 exact UTC hours. There were
350 matched predictions per method and delay, covering **238 distinct
dates**. The windows overlap. They cannot be treated as 350 independent
trials.

**Competing water forecast — N/A.** In the [NOAA Northern Gulf
model](https://tidesandcurrents.noaa.gov/ofs/ngofs2/ngofs.html) station
file for December 1 at 03 UTC we verified 481 six-minute times through
48 hours. The closest of 296 stations was Berwick, 3,655 m away, outside
our 1 km limit. [NOAA MCGL1](https://api.water.noaa.gov/nwps/v1/gauges/MCGL1)
reports a stage forecast (HGIFF). Neither provided a verified same-site
temperature match. See [the locations and clocks](agencies.json).
This screen does not rule out other products or a usable gridded
forecast. Holding a reading steady is a separate control.

## How close were the estimates?

Each number is root mean square error in °C against measured daily
river temperature. Smaller means closer, with more weight on large
misses. The delay means how far back from the forecast we stopped
accepting thermometer observations.

| Delay | Days | Hold | Calendar | Fixed memory | Fitted memory | No air | Weather | Adjusted without air | Adjusted with weather |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 h | 1–3 | 0.587 | 1.510 | 0.550 | 0.585 | 0.568 | 0.523 | 0.418 | 0.407 |
| 2 h | 4–7 | 1.149 | 1.645 | 0.949 | 0.964 | 0.920 | 0.775 | 0.886 | 0.778 |
| 2 h | 8–14 | 2.050 | 1.561 | 1.155 | 1.211 | 1.114 | 1.029 | 1.075 | 0.959 |
| 6 h | 1–3 | 0.590 | 1.510 | 0.567 | 0.604 | 0.588 | 0.542 | 0.448 | 0.436 |
| 6 h | 4–7 | 1.138 | 1.645 | 0.959 | 0.974 | 0.929 | 0.783 | 0.801 | 0.713 |
| 6 h | 8–14 | 2.071 | 1.561 | 1.161 | 1.219 | 1.119 | 1.034 | 1.030 | 0.955 |

1. [Memory](memory.json) measures how much warmer or colder the last
   72 hours were than the calendar average. Letting that difference
   fade over 14 days did better in week two than fitting the retained
   fraction to earlier years. Neither met the first-day and seasonal
   requirements.
2. The [weather screen](weather.md) recovered all 1,450 [NOAA GEFS](https://registry.opendata.aws/noaa-gefs/)
   2 m temperature messages for 25 previous-day 12 UTC control runs.
   Source dates left at least 4 h 38 min before the water start.
   [Franklin 3 NW](https://www.ncei.noaa.gov/data/normals-daily/1991-2020/access/USC00163313.csv)
   was the nearest complete standard reference at 35.2 km. The closer
   Morgan City series had 31 days with reduced support. The [archive](air.json)
   includes receipts, source times, interpolation results and rejected
   reference stations. We selected from a modern station list.
3. The [heat calculation](heating.md) used the channel's 11.40 m
   effective depth and a fixed heat transfer rate of 20 W/m² per °C
   for a response time of 27.61 days. Weather adds the predicted
   departure from normal air temperature. It helped in every pooled
   band versus the same calculation with no air departure. The
   [results](exchange.json) still show a loss against holding on day
   one and against fixed memory in the fourth quarter's second week.
   This calculation omits upstream heat transport and separate terms
   for sunshine, wind, rain and evaporation.
4. The [initial-condition study](initial.md) used earlier years to
   estimate how much weight to give the latest reading and the change
   since the same hour yesterday. The [results by day and season](initial.json)
   are exploratory because earlier trials used the same outcomes.
   At two hours of delay the day-one error fell from 0.356 holding
   to 0.252 °C. Day 14 fell from 2.487 to 1.079 °C. The middle 80%
   of signed day-14 errors ran from 1.22 °C too cold to 1.40 °C too
   warm. With six hours of delay, day 14 fell from 2.526 to 1.100 °C
   and the range was 1.32 °C too cold to 1.53 °C too warm.

Across week two the middle 80% of errors spanned 2.44 °C with the
adjusted weather method versus 5.71 °C for holding at two hours of
delay. At six hours those widths were 2.49 and 5.86 °C. Historical
spreads are descriptive. They do not establish future confidence limits.

**Why keep this out of production?** On the nine July–September starts
the adjusted estimate lost to holding in days 4–7 (0.587 versus
0.495 °C) and 8–14 (0.966 versus 0.736 °C). At six hours of delay
these losses persisted (0.620 versus 0.583 and 0.949 versus 0.831 °C).
Both delays failed the same two checks.

## What does this tell us about fishing?

The region's red drum settings distinguish water below 12 °C,
12 to below 28 °C, and 28 °C or warmer. In week two, the adjusted
estimate put 10 of 175 daily means in the wrong band at either
delay, versus 16 at two hours and 23 at six hours for holding.
At two hours both methods missed zero of 75 early dates and five
of 100 on days 4–7. A daily temperature band is only one habitat
input. These are not detections, a salinity test or a catch forecast.
See the [independent Louisiana trawl evidence](../red_drum_20261227/README.md).

## One winter forecast to check later

The [forward plan](forward.md) froze the input time at December 27,
12 UTC. Both histories contained all 72 hours. The latest water
reading was 9.8 °C at 10 or 06 UTC. The noon observation was excluded
because its version came later. The [water capture](prior.json) and
[all 60 weather fields](prior_air.json) were retrieved by 13:02:06 UTC.
The [predictions and controls](outlook.json) were [sealed](sealed.json)
at **13:04:33 UTC** before the first target. This was a research
forecast prepared then, with a 12-hour gap from input time to the
first full date. The 14 daily means cover December 28 through January
10 inclusive. Their midpoints are 22.92 to 334.92 hours after preparation.
No outcomes will be inspected before January 12, 2027 at 00 UTC.
A single winter example cannot resolve the summer failures.

## Reproduction

Use Python 3.13 from this directory in a clean checkout. Offline checks
use the saved JSON inputs. The Python tests also check time cutoffs,
historical comparisons, channel area and the forecast digest. The
archived exchange script retains an unused import under a file-specific
lint exception so its exact sealed hash remains verifiable.

```text
python morgan_water.py
python morgan_memory.py
python morgan_exchange.py
python morgan_start.py
python preserve.py
python -m pytest -q ../../../python/tests/test_morgan_heat.py
```

`preserve.py` checks an existing seal without replacing it. Keep the
original files untouched. Use a separate checkout for extraction from
original provider files. A new download may have different dates and
content. The scripts verify capture manifests, GRIB byte ranges and
checksums. Water and reference directories use `fetch.jsonl` with name,
URL, retrieval time, modification time and SHA-256. The forecast fields
use the [Longview archive format](../longview_weather_20261227/README.md).
Use h5py, NumPy and Rasterio with GRIB support for the raw reads.
The large original archives stay outside Git. The following arguments
are directories containing the corresponding receipts and raw files.

```text
python morgan_water.py USGS_QUARTERS
python gulf_match.py NOAA_GULF
python capture_air.py GEFS_GULF GEFS_LONGVIEW
python morgan_air.py GEFS_GULF GEFS_LONGVIEW NORMALS_CATALOGUE NORMALS_LOCAL
python early_water.py DEC27_SENSOR
python early_weather.py DEC27_WEATHER
```
