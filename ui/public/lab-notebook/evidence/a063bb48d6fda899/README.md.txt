# What an upstream thermometer adds at Longview

**The biggest gain came in the first three days of fall.** Adding
Dodson cut temperature error from 0.405 to 0.324 °C on the lower
Columbia in those hours. By week two it cut the error by just 0.040 °C.
On day 14 the river was almost a degree warmer on average than the
forecast said. In early summer, holding the latest temperature even
beat the two-station forecast on the dates shared with NOAA in 2026.

Keep these estimates out of the live model. The numbers describe
**historical replays** using archived readings. The team did not
issue those predictions. The NOAA comparison uses actual forecast
files. None of the four experiments measured catches or fish movements.
Each was registered on 27 December 2026 UTC at
`3804fc5d00aa0c262fcef6d8e9d047573f22be8c` before evaluating its own question.

## What could we measure?

We paired the [USGS thermometer near Dodson](https://waterdata.usgs.gov/monitoring-location/USGS-453630122021400)
with [NOAA Longview](https://tidesandcurrents.noaa.gov/stationhome.html?id=9440422).
The [source plan](protocol.md) required approved upstream hours and
the same unflagged Longview records as the [earlier seasonal test](../columbia_thermal_20261227/README.md).
Of 13 years, 2014 and 2015 had too little paired history to fit either
season. From 2014–26, 16,835 upstream hours qualified in the June–July
windows, 18,285 in September–October. The fall count excludes 625
provisional hours. The archive can change after forecast time. The
two assumed reporting delays test sensitivity to latency but cannot
reconstruct exactly which readings arrived on time.

* **Fit** six years, 2016–21. The daily 03 UTC starts gave 204 training
  examples for each early summer fit and 240 for fall. Each example
  used only preceding temperatures for its predictors. Seasonal averages
  and all fitted coefficients came from those six years.
* **Evaluate** every third day at 03 UTC during June 5–July 8 and
  September 5–October 14 from 2022–26. Early summer had 12 retained starts
  in each of 2022, 2023, 2024 and 2026. Only three qualified in 2025, so
  that window failed the minimum of six. Fall had 14, 14, 14, 6 and 11
  starts respectively. These dates are outside fitting but overlap
  earlier research. Both delays kept the same 107 starts.

The [Dodson data and receipts](dodson.json), [local observations](../columbia_thermal_20261227/seasonal-inputs.json)
and [coverage by date](coverage.json) include missing observations and
the sampling decisions. No readings were filled in to meet the rules.

## How close did the forecasts come to measured water?

All errors below are root mean square errors (RMSE) in °C. Smaller is
closer. **Hold** repeats the last Longview reading. **Memory** adjusts
the seasonal average by how warm or cool the previous three days were.
**Local** learns from the recent Longview temperature and its change.
**Both** adds the same information at Dodson. This can capture a shared
weather pattern as well as moving water. It cannot tell us the travel time.

| Season | Delay | Lead days | Hold | Memory | Local | Both | Middle 80% of errors for both |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| Early summer | 2 h | 1–3 | 0.465 | 0.580 | 0.470 | 0.440 | −0.58 to +0.53 |
| Early summer | 2 h | 4–7 | 0.951 | 0.826 | 0.768 | 0.759 | −0.94 to +0.91 |
| Early summer | 2 h | 8–14 | 1.657 | 0.992 | 0.908 | 0.906 | −1.25 to +1.18 |
| Early summer | 6 h | 1–3 | 0.551 | 0.599 | 0.496 | 0.467 | −0.62 to +0.57 |
| Early summer | 6 h | 4–7 | 1.106 | 0.836 | 0.784 | 0.776 | −0.95 to +0.94 |
| Early summer | 6 h | 8–14 | 1.836 | 0.998 | 0.915 | 0.914 | −1.26 to +1.20 |
| Fall | 2 h | 1–3 | 0.467 | 0.431 | 0.405 | 0.324 | −0.51 to +0.25 |
| Fall | 2 h | 4–7 | 0.871 | 0.728 | 0.768 | 0.671 | −1.13 to +0.28 |
| Fall | 2 h | 8–14 | 1.477 | 1.063 | 1.072 | 1.032 | −1.68 to +0.15 |
| Fall | 6 h | 1–3 | 0.439 | 0.446 | 0.420 | 0.337 | −0.53 to +0.26 |
| Fall | 6 h | 4–7 | 0.818 | 0.739 | 0.777 | 0.682 | −1.16 to +0.28 |
| Fall | 6 h | 8–14 | 1.397 | 1.069 | 1.077 | 1.037 | −1.69 to +0.15 |

Each delay had 3,456 paired hours in early summer and 4,248 in fall
in days 1–3. Days 4–7 had 4,608 and 5,663. Days 8–14 had 8,064 and
9,900, covering 3,840 and 4,721 distinct hours. Repeated targets make
these errors dependent. The range is the 10th to 90th percentile of
forecast minus measured temperature. Negative means too cold. These
are historical errors and do not give a guaranteed forecast interval.

On **day 14** with a two-hour delay, errors were 0.932 °C in early
summer and 1.185 °C in fall. The fall errors had a mean of −0.928 °C
and a middle range of −1.88 to −0.03 °C. The improvement over the
local fit fell short of the [5% rule](arrival.md) in week two in both
seasons. The [complete results](arrival.json) include each lead day,
each year's comparison, the seasonal average, fitted coefficients,
spread across starts and all failed checks.

## Did we beat NOAA on the same hours?

We compared only the hours **after publication** through hour 72 of
23 original 03 UTC SSCOFS forecasts in 2026. Each had 69 matching hours.
The estimate at the Longview model station, about 239 metres away,
uses a nominal sensor immersion of 3.004 metres. The final column
shows the best and worst possible errors if we allowed any temperature
within NOAA's vertical profile at each hour. These bounds use the
observations for diagnosis. Neither is an alternative forecast.

| 2026 season | Delay | Hours | Hold | Local | Both | NOAA | NOAA profile bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Early summer | 2 h | 828 | 0.458 | 0.509 | 0.491 | 1.942 | 1.925–1.953 |
| Early summer | 6 h | 828 | 0.540 | 0.546 | 0.525 | 1.942 | 1.925–1.953 |
| Fall | 2 h | 759 | 0.392 | 0.306 | 0.268 | 1.795 | 1.778–1.812 |
| Fall | 6 h | 759 | 0.359 | 0.324 | 0.282 | 1.795 | 1.778–1.812 |

The replay came closer than NOAA in both seasons. NOAA ran cold by
1.88 and 1.76 °C on average. Holding won in early summer at two hours,
and at six hours the replay's advantage over holding was less than 5%.
Only fall passed the [paired comparison](agency.md). This selected
replay cannot establish a live win. After hour 72 this product gives
no same-cycle comparison. See the [forecast profiles and receipts](profiles.json)
and [matched daily and pooled scores](agency.json).

## Did the change help the fishing model?

The [daily test](daily.md) applied the actual fall Chinook temperature
factor to full UTC dates. The model changes category at 18 and 20.5 °C.
For a 03 UTC start only the next 13 calendar dates fit completely.
Counts below are predictions in the wrong band. The last column counts
missed days at or above 20.5 °C followed by false alarms for **Both**.

| Season | Delay | Dates ahead | Predictions | Hold | Local | Both | Misses / false alarms |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| Early summer | 2 h | 1–3 | 144 | 23 | 20 | 20 | 4 / 0 |
| Early summer | 2 h | 4–7 | 192 | 53 | 38 | 39 | 12 / 2 |
| Early summer | 2 h | 8–13 | 288 | 121 | 66 | 68 | 32 / 5 |
| Early summer | 6 h | 1–3 | 144 | 23 | 18 | 20 | 4 / 0 |
| Early summer | 6 h | 4–7 | 192 | 65 | 39 | 41 | 13 / 2 |
| Early summer | 6 h | 8–13 | 288 | 133 | 67 | 68 | 32 / 5 |
| Fall | 2 h | 1–3 | 177 | 41 | 24 | 20 | 4 / 2 |
| Fall | 2 h | 4–7 | 236 | 87 | 55 | 52 | 10 / 4 |
| Fall | 2 h | 8–13 | 354 | 194 | 71 | 71 | 8 / 2 |
| Fall | 6 h | 1–3 | 177 | 35 | 26 | 21 | 4 / 2 |
| Fall | 6 h | 4–7 | 236 | 77 | 57 | 51 | 9 / 4 |
| Fall | 6 h | 8–13 | 354 | 161 | 71 | 70 | 8 / 2 |

In the first three fall days the two-station model made four fewer
category errors than the local model at two hours, but it raised
two false hot alarms versus one. In the second week of fall just five
distinct hot dates qualified. We required ten. Summer errors sometimes
increased. Keep the rule and inputs unchanged. [Full daily results](daily.json)
give the distinct dates, each year and the missed days at both cutoffs.
Scoring one habitat input at one gauge leaves fish presence, movement,
angler effort and catch rates unanswered.

## Reproduction

Use Python 3.11+ with the repository Python packages and NumPy.
From this directory run the following in order. All four check the
saved evidence offline. The [tests](../../../python/tests/test_upstream_heat.py)
exercise reporting delays, held years, hour matching, full dates and
every recorded score.

```sh
python paired_sources.py
python arrival.py
python official.py
python habitat.py
```

To verify raw extractions, pass a separate original capture directory
as a positional argument to `paired_sources.py` and `official.py`. The
latter also needs h5py. The original directories contain the named
files plus a `fetch.jsonl` with a line per receipt including its key
as `name`. URLs and digests are in the compact inputs. Later files can
change. A new retrieval also changes its own timestamp. Keep new
downloads separate from the frozen snapshots.
