# Water temperature for striped bass habitat in New York Harbor

**The stations disagree too often to use one temperature everywhere.**
On summer dates in 2021–25, The Battery and Sandy Hook would have given
different temperature ratings on 38% of the dates when both had enough
readings. A local forecast that lets warm and cold spells fade helped
in the second week at all three sites. It still made mistakes in the
first few days. Keep these estimates out of the published habitat map.

The two studies were registered on December 27, 2026 UTC at
`2c413af12eb527d4f11546e4c291d5fca22b6455`. These are checks against measured
water. No fish outcomes were used. The [separate fishing interviews](../hudson_bass_20261227/README.md)
cannot tell us which thermometer, if any, represented a particular trip.

## Can the stations substitute for one another?

We checked the [NOAA CO-OPS archive](https://api.tidesandcurrents.noaa.gov/api/prod/)
from 2010 through 2025 using a [fixed screening plan](protocol.md).
Each gauge had 140,256 possible hourly readings.
[The Battery](https://tidesandcurrents.noaa.gov/stationhome.html?id=8518750)
supplied 138,969 clear readings.
[Bergen Point West Reach](https://tidesandcurrents.noaa.gov/stationhome.html?id=8519483)
supplied 119,114 and [Sandy Hook](https://tidesandcurrents.noaa.gov/stationhome.html?id=8531680)
supplied 123,739. At each site enough dates qualified to test a
local forecast. Missing hours were left empty. The [source file](stations.json)
contains flagged and empty counts, station identities, retrieval
times, hourly values and hashes.

We averaged at least 20 shared hours on a UTC date and applied the
[striped bass temperature rule](../../../regions/ny-harbor/fishing.toml)
to each daily mean. The rating changes at 8, 20 and 24 °C. The table
shows 2021–25. A negative difference means the first station was
cooler. RMSE gives more weight to large differences.

| First and second stations | Season | Shared dates | Mean difference °C | RMSE °C | Different rating |
| --- | --- | ---: | ---: | ---: | ---: |
| Battery and Bergen | Spring | 169 | −1.68 | 1.97 | 12.4% |
| Battery and Bergen | Fall | 183 | −0.10 | 0.89 | 3.3% |
| Battery and Bergen | Summer | 361 | −0.91 | 1.15 | 32.7% |
| Battery and Bergen | Winter | 417 | −0.64 | 1.39 | 9.8% |
| Battery and Sandy Hook | Spring | 244 | −1.38 | 1.66 | 8.2% |
| Battery and Sandy Hook | Fall | 305 | +1.45 | 1.69 | 12.1% |
| Battery and Sandy Hook | Summer | 474 | −1.29 | 1.81 | 38.4% |
| Battery and Sandy Hook | Winter | 516 | +0.75 | 1.67 | 15.7% |
| Bergen and Sandy Hook | Spring | 113 | +0.55 | 1.63 | 8.8% |
| Bergen and Sandy Hook | Fall | 183 | +1.52 | 1.95 | 16.4% |
| Bergen and Sandy Hook | Summer | 232 | −0.46 | 1.15 | 22.0% |
| Bergen and Sandy Hook | Winter | 342 | +1.27 | 1.96 | 17.5% |

Spring covers April–May, fall October–November, summer June–September
and winter December–March within each calendar year. We required
RMSE at most 0.5 °C and at most 5% different ratings in every season
and period. No pair passed. Bergen and Sandy Hook also lacked the
required three recent years of overlap in spring, summer and winter.
The [full comparison](support.json) gives earlier years, spreads and
the coverage of every season including the 2020 inventory.

## How well could we forecast the temperature locally?

The [replay](decay.md) used a seasonal average at each station and
the recent difference from that average. We used only 2010–19 to
estimate the normal temperatures and a separate rate of fading for
each lead, station and season. The comparison used weekly starts at
23 UTC from January 5 through December 16 in 2021–25. We assumed
two or six hours of reporting delay. The observations could have been
revised since the nominal issue dates. These forecasts were never
issued. There is no matched competitor result in this test.

Each delay retained 243 of 250 starts at The Battery, 142 at Bergen
and 205 at Sandy Hook. Each start needed the preceding readings and
all 14 days of subsequent measurements. Only one recent year supplied
six complete spring starts at Bergen. The rule required three.

The table gives RMSE in °C at the two-hour delay. Lower is closer.
Hold repeats the last reading. Fixed uses the local seasonal average
plus the recent departure fading over 14 days. Fitted learns how much
of that departure remains. The last two columns count dates where the
temperature factor was wrong, comparing the same observations.

| Station | Days ahead | Dates | Hold | Fixed | Fitted | Hold wrong | Fitted wrong |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Battery | 1–3 | 729 | 0.494 | 0.465 | 0.466 | 41 | 43 |
| Battery | 4–7 | 972 | 0.994 | 0.733 | 0.726 | 118 | 105 |
| Battery | 8–14 | 1,701 | 1.711 | 0.911 | 0.887 | 328 | 199 |
| Bergen | 1–3 | 426 | 1.056 | 0.649 | 0.645 | 31 | 34 |
| Bergen | 4–7 | 568 | 1.423 | 0.992 | 0.967 | 88 | 72 |
| Bergen | 8–14 | 994 | 2.009 | 1.343 | 1.255 | 253 | 153 |
| Sandy Hook | 1–3 | 615 | 1.041 | 1.045 | 1.030 | 89 | 75 |
| Sandy Hook | 4–7 | 820 | 1.735 | 1.389 | 1.356 | 204 | 126 |
| Sandy Hook | 8–14 | 1,435 | 2.360 | 1.477 | 1.456 | 370 | 234 |

**On day 14 alone**, the middle 80% of errors show the range of past
misses in °C. Negative means the estimate was too cold. The sample
overlaps between leads. The two delays also reuse the same measurements.
Do not treat the spread as a guaranteed prediction interval.

| Station | Delay | Hold RMSE | Fitted RMSE | Middle 80% of fitted errors |
| --- | --- | ---: | ---: | --- |
| Battery | 2 h | 2.067 | 0.956 | −1.21 to +1.13 |
| Battery | 6 h | 2.084 | 0.959 | −1.21 to +1.12 |
| Bergen | 2 h | 2.295 | 1.329 | −1.94 to +1.07 |
| Bergen | 6 h | 2.205 | 1.336 | −1.96 to +1.06 |
| Sandy Hook | 2 h | 2.626 | 1.466 | −1.87 to +1.93 |
| Sandy Hook | 6 h | 2.649 | 1.469 | −1.88 to +1.97 |

The improvement in the second week did not extend to all early
forecasts. At Bergen with a six-hour delay, holding missed by 0.628 °C
over days 1–3 and the fitted estimate missed by 0.666 °C. The fitted
approach also failed to improve by 5% over fixed decay in every band.
Keep the station records separate. The [full results](decay.json)
include every exclusion, fitted coefficient, the seasonal control,
annual checks, each lead, uncertainty and failed conditions.

## Reproduction

Run from this folder with Python 3.11+, NumPy and the repository
Python modules available. Both commands verify the frozen data offline.
See the [tests](../../../python/tests/test_harbor_heat.py) for the
observation cutoff and common-hour checks.

```sh
python thermometers.py
python local_decay.py
```

To verify extraction with the original NOAA files, pass the directory
of 48 downloads as the positional argument to thermometers.py. It
must include fetch.jsonl with the recorded receipt fields and filename
as name. Source URLs and hashes are in stations.json. Do not overwrite
the recorded receipts with a later capture.
