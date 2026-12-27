# A local temperature outlook for New York Harbor

**Recent warming and cooling mattered at The Battery.** With a morning
cutoff and a two-hour delay, the typical size of a miss over the first
three days fell from 0.50 °C to 0.40 °C in historical testing. Repeating
the last reading missed by 0.53 °C. The improvement came from giving
more weight to recent changes. It did not change week two. We have
[sealed the next 14 days](outlook.json) at this one thermometer for
an independent check. No results from that period are in this report.

These are four studies on 27 December 2026 UTC, starting from revision
`7f5a3a1ccf79411e114f0e226b02d141c2c3f7b2`. A better estimate of water temperature is one
step toward testing habitat. The [striped bass temperature rating](../../../regions/ny-harbor/fishing.toml)
can change at 8, 20 and 24 °C. It cannot tell us where the fish were
or whether an angler caught one. The public forecast is unchanged.

## What could we compare with NOAA?

**N/A for temperature in the sampled NYOFS station forecasts.** NOAA's
[New York and New Jersey service](https://tidesandcurrents.noaa.gov/ofs/nyofs/nyofs.html)
describes levels and currents and also mentions temperature in a
disclaimer. We [checked the files](protocol.md). NOAA's
[January](https://www.ncei.noaa.gov/thredds/catalog/model-nyofs-files/2025/01/catalog.html),
[April](https://www.ncei.noaa.gov/thredds/catalog/model-nyofs-files/2025/04/catalog.html),
[July](https://www.ncei.noaa.gov/thredds/catalog/model-nyofs-files/2025/07/catalog.html)
and [October](https://www.ncei.noaa.gov/thredds/catalog/model-nyofs-files/2025/10/catalog.html)
2025 catalogues list four station cycles on the fifth of each month.

We inspected the two evening UTC cycles on each of those dates.
[All eight headers](nyofs.json) list 45 positions, including names
near our three sites. Their six-minute axes span 54 hours, longer
than the 30 hours described on the service page. The files contain
water level, air velocity and water velocity. None has a temperature
field. The 17 UTC files were created before 23 UTC, the 23 UTC files
after it. Creation time alone cannot establish public availability.
Bottom depths cannot verify a thermometer depth. No match, no points,
no conclusion about other NOAA products or water level performance.

## How much closer were the first three days?

[The previous approach](../harbor_heat_20261227/README.md) let the
difference from normal fade with time. Its three-day input average can
lag a sudden change. The [new calculation](recent.md) uses the change
from the last three days to the last day, then from that day to the
last six hours. It learns their weights for each site, season and
early lead. It can move an estimate at most 2 °C either way.

We fit only on 2010–19 and used the same weekly 2021–25 starts as the
previous test. We already knew the old results. The records are
archived, can include revisions and do not prove real-time skill.
Every method used the same complete dates, missing-hour checks and
assumed delays. The 23 UTC replay reproduced all earlier control errors.
In the table each cell gives RMSE in °C and the number of wrong
temperature ratings in parentheses. RMSE gives extra weight to large
misses. The last column shows the middle 80% of signed trial errors.
Negative means too cold.

| Site | Delay | Days scored | Hold last | Fixed decay | Fitted decay | Recent change | Spread °C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The Battery | 2 h | 729 | 0.494 (41) | 0.465 (45) | 0.466 (43) | 0.356 (33) | −0.38 to +0.49 |
| The Battery | 6 h | 729 | 0.484 (34) | 0.482 (45) | 0.482 (44) | 0.377 (34) | −0.48 to +0.44 |
| Bergen Point | 2 h | 426 | 1.056 (31) | 0.649 (34) | 0.645 (34) | 0.549 (21) | −0.67 to +0.57 |
| Bergen Point | 6 h | 426 | 0.628 (33) | 0.672 (34) | 0.666 (33) | 0.571 (27) | −0.82 to +0.52 |
| Sandy Hook | 2 h | 615 | 1.041 (89) | 1.045 (78) | 1.030 (75) | 0.893 (70) | −1.23 to +1.04 |
| Sandy Hook | 6 h | 615 | 1.052 (85) | 1.071 (79) | 1.055 (74) | 0.950 (68) | −1.29 to +0.91 |

The Battery and Sandy Hook passed the [full checks](tendency.json)
at both delays. Bergen only had one qualifying spring year where
three were required. Its fall error with six hours of delay rose
from 0.502 °C holding to 0.646 °C with the change.

## Could we use the morning data?

We [moved the cutoff](morning.md) to 14 UTC, nine hours earlier, and
fit the weights again on the same early years. We still scored the
next 14 full UTC dates. These [morning results](morning.json) cover
243 starts at The Battery and 205 at Sandy Hook for each delay.

| Site | Delay | Hold last | Fixed decay | Fitted decay | Recent change | Spread °C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The Battery | 2 h | 0.533 (42) | 0.502 (45) | 0.502 (44) | 0.399 (38) | −0.55 to +0.44 |
| The Battery | 6 h | 0.568 (43) | 0.517 (46) | 0.518 (48) | 0.415 (40) | −0.54 to +0.49 |
| Sandy Hook | 2 h | 1.164 (80) | 1.101 (82) | 1.085 (77) | 0.964 (67) | −1.33 to +1.03 |
| Sandy Hook | 6 h | 1.103 (68) | 1.125 (81) | 1.109 (78) | 0.976 (72) | −1.21 to +1.26 |

Sandy Hook missed the habitat category four more times than holding
under the longer delay. Only The Battery qualified at both delays.
Its two-hour trial missed by 0.746 °C on days 4–7 and 0.897 °C on
days 8–14. On day 14 alone its error was 0.963 °C, versus 2.133 °C
holding. The historical middle 80% was −1.21 to +1.13 °C. The late
estimates are exactly the earlier fitted method. Overlapping target
dates and shared observations make the samples dependent. These
ranges describe past misses and cannot guarantee future accuracy.

## Prospective check still open

The [research plan](forward.md) allows a single forecast before the
targets. The [observations](intake.json) arrived at 14:44:56 UTC.
The two filters kept 72 hours each, ending at 12 and 08 UTC.
We [sealed the outlook](sealed.json) at 14:45:46 UTC on December
27, 2026. This is its actual preparation time. The 14 UTC input
clock does not certify earlier delivery. December 28 through
January 10 have daily midpoints 21.24 to 333.24 hours ahead.
At the two-hour delay, the estimates start at 8.55 °C and end
at 6.73 °C, compared with 8.60 °C held constant. The first
check against observations can take place on January 12, 2027 UTC.
One winter start cannot establish performance across seasons.

## Reproduction

Run from this directory with the project Python packages and NumPy.
The [regression tests](../../../python/tests/test_harbor_forecast.py)
check the time cutoffs, earlier scores, acceptance rules and seal.
These commands verify the committed evidence offline.

```sh
python nyofs_headers.py
python harbor_tendency.py
python harbor_morning.py
python battery_outlook.py
python -m pytest -q ../../../python/tests/test_harbor_forecast.py
```

For raw checks in a separate checkout, pass the NYOFS download
directory to nyofs_headers.py with SciPy installed. Pass the separate
Battery download directory to battery_outlook.py. Each requires
fetch.jsonl with name, url, sha256, retrieved and modified fields
and the corresponding original files. Stored URLs, hashes and
times identify the inputs. Later versions may differ. The scripts
verify existing evidence and leave the outlook intact.
