# Does upstream weather guidance improve the next river forecast?

**The official Passaic forecasts were closer over three days.** The trial
beat holding the last reading at both gauges. At Pine Brook it also beat
the official forecast on day one. By day three, its error was roughly
twice the official error there and almost three times as large at Little
Falls. Neither river qualifies for a model change.

## Same start, same target and same measurement

We replayed an experimental Sturgeon calculation at the exact times of
ten [National Weather Service river forecasts](https://mesonet.agron.iastate.edu/request/hml.php)
from December 14–23, 2026. The official forecasts were actually issued.
The trial used historical inputs and was calculated later. Both used the
same target times and the same measured discharge. Each day of lead has
40 pairs per gauge. Error is root mean square error (RMSE) in cubic metres
of water per second. Lower is better.

| Gauge and horizon | Official | Sturgeon trial | Hold the last reading |
|---|---:|---:|---:|
| Pine Brook, day 1 | 13.56 | **4.76** | 6.75 |
| Pine Brook, day 2 | **13.71** | 16.06 | 21.81 |
| Pine Brook, day 3 | **15.28** | 30.02 | 37.08 |
| Pine Brook, all 120 readings | **14.21** | 19.85 | 25.14 |
| Little Falls, day 1 | **9.20** | 16.32 | 17.18 |
| Little Falls, day 2 | **16.94** | 40.55 | 45.26 |
| Little Falls, day 3 | **24.89** | 69.33 | 75.73 |
| Little Falls, all 120 readings | **18.17** | 47.32 | 51.89 |

The trial took the last downstream reading stored before each issue
and moved it up or down with the earlier upstream forecast at Chatham.
That driver was 6.7–25.1 hours old, with its timing checked separately
for each site. We used no downstream competitor forecast in the calculation.
The initial measured flow was 2–5.55 hours old. With tighter deadlines
on the official forecast, one cannot assume it had access to the same
observations. [Protocol](aligned.md) and [results](later-results.json).

**How much could the error vary?** At Pine Brook the median error across
the ten starts was 8.33 for the trial, but the worst start missed by
55.30. Official errors ranged from 6.67 to 23.15, with a median of 13.30.
At Little Falls the worst trial start missed by 127.12 against 40.21
for the official forecast. The 90th percentile of individual absolute
misses at Little Falls was 63.40 for the trial, 32.00 for the agency.
Nearby starts share weather and observations. These small samples do
not provide calibrated prediction intervals.

The Pine Brook trial was closer while the upstream signal lasted, with
12.11 against the agency's 13.61 on 91 targets. After that, misses grew
to 34.20 against 15.94 on 29 targets. At Little Falls the trial was
already well behind while that input lasted, 35.83 versus 14.96. We need
to check the intervening river and tributaries as well as forecast length.

## What the published 14-day forecasts actually did

These are the earlier **issued Sturgeon forecasts**, with two Green
River starts on December 11–12 and four Passaic starts on December 10–13.
The original forecast and its own last-reading control share 959 target
and measurement pairs. None of those Sturgeon issues had an identical
NOAA start. A direct comparison on the original issues is unavailable.

| Station | Day 1 issued / held | Day 14 issued / held | Day 14 issued range across starts | All targets issued / held |
|---|---:|---:|---:|---:|
| Green near Auburn | 11.71 / 11.71 | 19.43 / 19.43 | 15.4–22.8 | 19.47 / 19.47 |
| Passaic at Pine Brook | 1.88 / 1.72 | 71.00 / 71.14 | 2.5–99.5 | 21.28 / 21.34 |
| Passaic at Little Falls | 2.39 / 2.64 | 174.87 / 174.64 | 11.4–272.6 | 51.96 / 51.84 |

There were 48 first-day and eight day-14 readings at Auburn. The Passaic
had 96 and 16 respectively at each site. The ledger samples hourly for
the first two days and every six hours thereafter. Pooling every target
therefore weights early days more heavily. See [the daily results](results.json)
and the [paired data](pairs.json). The comparison above at NOAA's own
issues has a different date range and a shorter horizon.

For context only, at the same targets inside an **older** NOAA forecast
we used linear interpolation between its six-hour predictions. At Auburn
the 153 common targets gave issued error 19.57 versus 18.40 for NOAA,
but requiring a six-hour issue delay raised the agency error to 27.46.
On the 37 exact NOAA times those agency errors were 25.86 and 40.76,
compared with 21.70 for Sturgeon. At Pine Brook and Little Falls, 196
overlapping targets each gave 3.21 versus 8.85 and 7.43 versus 7.94.
Only nine at each were exact NOAA forecast times. The comparison at
Little Falls reversed on those nine, 4.88 against 1.72. Differences
in age and coverage prevent a ranking. [Matched sampling plan](matched.md).

## Which forecasts did we actually find?

The [NOAA Middle Atlantic station list](https://www.weather.gov/media/marfc/RVFChanges.pdf#page=8)
and NWPS returns identify [Chatham](https://api.water.noaa.gov/nwps/v1/gauges/CAMN4),
[Pine Brook](https://api.water.noaa.gov/nwps/v1/gauges/PINN4) and
[Little Falls](https://api.water.noaa.gov/nwps/v1/gauges/LTFN4). The
December 27 capture had 11 future points per gauge, about 63 hours
remaining. The earlier issued Sturgeon starts could use 54–57 hours of
Chatham forecasts at both delay rules. The archived messages label
discharge as flow in thousands of cubic feet per second.

The Green at [Palmer](https://api.water.noaa.gov/nwps/v1/gauges/GPUW1)
had no forecast in the checked sources. The site appears in the
[Corps inventory](https://water.sec.usace.army.mil/overview/nws/locations/gpuw).
The [station below Howard Hanson Dam](https://api.water.noaa.gov/nwps/v1/gauges/HAHW1)
is a different gauge. The captured flow there describes the river
below the dam. No independently dated operator release schedule at
Palmer was verified. At [Auburn](https://api.water.noaa.gov/nwps/v1/gauges/AUBW1)
discharge is the **first** data field and stage the second. Both the dam
site and Auburn had 37 future values, about 219 hours after retrieval.
[Availability plan](protocol.md) and [source receipts](inventory.json).

## What failed and what to keep investigating

* **Green.** We applied the [below-dam adjustment](green.md) as a
  separate experiment. It ignores the distance and possible changes
  before Palmer. Through the last arrival the error rose from 19.57 to
  20.84. With the older issue rule it rose to 20.42. The apparent
  day-14 improvement from 19.43 to 2.87 vanished with the older driver,
  which gave 20.42. Reject this adjustment.
* **Passaic.** On the four early starts the [fixed travel rule](passaic.md)
  lowered error through the last arrival at Pine Brook from 3.29 to
  1.74 and at Little Falls from 8.81 to 8.02. It hurt days 6–10 at
  both sites in the first half. Reject indefinite continuation.
* **Later starts.** On December 14–23 the [12-hour transition](transition.md)
  returned to the published model after the upstream forecast ended.
  With a six-hour issue delay, all ten starts had inputs. Through the
  last arrival Pine Brook improved from 11.36 to 7.67 and Little Falls
  from 26.67 to 24.15. Afterward, at Pine Brook the transition missed by
  50.86 compared with 48.79 for indefinite continuation. At Little Falls
  it missed by 123.06 compared with 120.59. The one-hour rule gave the
  same decision. Two starts lacked usable upstream inputs then, leaving
  148 fallback targets per site. The first accounting grouped those
  fallbacks with later targets. Separating them preserved both rejections.
  The later issues provide 740 pairs per site through day 13, none on
  day 14. The [complete results](later-results.json) preserve each split,
  issue and lead band. Withhold the transition.

The [archived forecasts](https://mesonet.agron.iastate.edu/request/hml.php)
give issue times. The independent text bulletin queries returned no
messages, so historical receipt times cannot be confirmed. We cannot
count the positive portions of these replays as live improvements.
No production settings or reported competitor scores changed.

## Reproduce the six checks

Revision d7311609dd183e500ced58816b25f62d5afa3014. From this directory with
the Python project dependencies installed, use the saved data and run
the following commands.

```sh
python -B river_trial.py
python -B later.py
```

The [first analysis](river_trial.py) verifies original issue-time
controls against the [frozen earlier study](../field_outlook_20261227/trials.json).
The [later analysis](later.py) uses a separate [input receipt](later-inputs.json)
and [time-matched sample](later-pairs.json). Both verify source digests
and recompute the saved results. [Offline tests](../../../python/tests/test_green_passaic.py)
check timing, availability and the treatment of gaps.

For full extraction, [intake_rivers.py](intake_rivers.py) takes the original
capture directory containing the files in inventory.json and fetch.jsonl
with a row per receipt and the filename as name. Use `--store PATH` to
verify original publication clocks. [Selected historical issues](forecasts.json)
are separate from the December 27 metadata checks. Run `later.py --raw PATH`
with the second capture folder and its own receipt file. Subsequent
live responses will differ. The two read-only extractors
[extract_rivers.py](extract_rivers.py) and [extract_later.py](extract_later.py)
take the original runner store path and a new output filename. Later
revisions of USGS readings can change the verification pairs.
