# Can we predict fishing at the mouth of the Columbia?

The strongest signal in this study was the **predicted daily change from
low to high water**. For Chinook, adding tidal range reduced error by
10–20% against the stronger calendar control across the two later groups
and four forecast windows, rounded to whole percentages. The same method
made coho predictions worse in the first group. The thermal rule failed.

This measures **fish kept per 100 reported anglers** on particular dates.
It says little about how many salmon were in the water or whether a given
angler had a bite. Gear, targets, regulations, where people fished and who
was interviewed can all affect the estimates. We have no matched commercial
or agency fishing forecast, no saved daily issue of these catch reports
and no verified last available catch reading at forecast time. These
historical checks do not justify a live fishing recommendation.

## What was actually measured?

The [source check](protocol.md) found two different windows into Buoy 10.

* [Washington's reports](https://wdfw.wa.gov/fishing/reports/creel/buoy10)
  list boats, anglers and kept fish. The state describes the reports as
  preliminary and updated weekly. We found 681 distinct dates in 2014–25.
  The fishing tests retained 209 dates in August 1–21 with at least ten
  anglers, including dates when no fish were kept. Exclusions include
  missing or marked catches, closures identified in the report, charter
  and private boat splits, mixed jetty samples and missing effort.
  Absence of a comment cannot establish identical fishing rules.
* [Oregon's index](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/columbia.asp)
  calls these sample reports. The actual columns distinguish estimated
  trips and catches in [2023](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/docs/B10_2023.pdf)
  and [2025](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/docs/B10_2025.pdf)
  from sampled anglers and reported catches in [2024](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/docs/B10_2024.pdf).
  We checked the row totals and printed retained rates. Six of the 183
  August and September dates had zero effort, leaving 177 dates.
  Each year's rates use only that report's own denominator.

No Washington or Oregon result from 2026 was scored or used for selection.
Public source pages can change. See the [inventory and digests](inventory.json).
The original agency tables remain with their respective publishers.

## Chinook season at the mouth

The [existing season settings](../../../regions/columbia/fishing.toml) give
September a slightly higher weight than August. In Oregon we instead saw
32–56% as many encounters per unit of effort in September as in August.
The [timing comparison](timing.md) counts both kept and reported released
fish. Individual fish can appear more than once.

| Oregon year | August Chinook per 100 | September Chinook per 100 | Half the encounters reached | Date from the model calendar | Date from effort alone |
| --- | ---: | ---: | --- | --- | --- |
| 2023, estimated trips | 54.8 | 30.6 | Aug 20 | Aug 19 | Aug 18 |
| 2024, sampled anglers | 50.5 | 16.1 | Aug 21 | Aug 23 | Aug 23 |
| 2025, estimated trips | 71.1 | 32.4 | Aug 20 | Aug 22 | Aug 22 |

The midpoint dates look close because the calculations use the actual
timing of fishing effort. Calendar weights helped by one day in 2023 and
did nothing for the other two years. Coho encounters per unit effort
rose in September all three years. A shift in targets is one possible
explanation. [Monthly rates](timing.json) include the retained-only check.
Do not move a habitat or migration rule based on landings alone.

## Tests on later Washington seasons

We fit on 111 dates in 2014–19, then tested on 44 dates with 7,411 reported
anglers in 2020–22 and 54 dates with 7,262 in 2023–25. We scored the same
dates for each species. Each entry is root mean square error in kept fish
per 100 anglers, weighted by that day's angler count. Smaller is better.

| Species and summers | Flat August rate | By week | Week plus range, day 1 | Days 2–5 | Days 6–10 | Days 11–14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinook 2020–22 | 10.45 | 10.04 | 8.07 | 8.05 | 8.03 | 8.18 |
| Chinook 2023–25 | 9.20 | 9.28 | 8.27 | 8.23 | 8.24 | 8.31 |
| Coho 2020–22 | 9.27 | 9.26 | 10.90 | 11.07 | 11.21 | 11.08 |
| Coho 2023–25 | 14.61 | 14.69 | 14.23 | 14.41 | 14.47 | 14.67 |

A [week alone](weeks.md) failed both species' thresholds. Even when
restricted to dates explicitly naming both fish in 2022–25, Chinook error
fell only from 9.72 to 9.37. See [year-by-year results](weeks.json).

**Water first.** We tested the model's existing four-component harmonic
fit at [NOAA Astoria](https://tidesandcurrents.noaa.gov/stationhome.html?id=9439040).
A 30-day window before each issue gave a forecast of the daily range.
The calculation used no heights on or after the issue. It beat holding
the previous complete day's range at each lead in all three periods.
For 2023–25 at day 14 the errors were 33 cm and 50 cm respectively,
with a median absolute miss of 22 cm and a worst miss of 68 cm for the
harmonic forecast. These are [daily range errors](tide.json), separate
from water-level or tide-phase accuracy. [Water test design](tide.md).

**Fishing next.** Adding the predicted range to the calendar passed the
[Chinook screen](tide-catch.md). The training years associated smaller
ranges with more kept Chinook per reported angler within a week. This
cannot identify a cause or the best time of day. The same days enter
several lead windows and the gauge represents only one location. See
[all leads and both species](tide-catch.json). Require independent checking
before considering even a limited display. Reject the coho adjustment.

**Water temperature.** We tested the existing adult Chinook bands using
the local water temperature day that ended 48 hours before each origin.
Day-one error rose from 10.45 to 21.72 in 2020–22. The last group improved
on the available 2023 dates, but those all fell in one thermal band.
The [NOAA requests](temperature.json) returned no temperatures for the study
period in 2024 or 2025, including on the six-minute service. No substitute
station was used. See the [temperature protocol](temperature.md). This
failure concerns retained catch. It cannot tell us the physiological
effect of heat on the fish.

## Reproduce the checks

Underlying revision ef376c39577853bb8c33d691f632f17e6943a254.
Input receipts are in inventory.json, temperature.json and tide.json.
Archive files outside the repository under the specified filenames. The
original fetch.jsonl is one JSON object per file with its receipt fields
plus name. Capture times use UTC seconds. Exact source bytes are needed
to check archived digests. Later changes to web pages or observations
can prevent exact reproduction. These are retrospective tests on revised
data. Historical publication times were unavailable.

Install the project Python dependencies plus lxml for this study. We used
Python 3.14.7, lxml 6.1.1 and pypdf 6.16.1. From this directory, with
RAW pointing to the source archive, run the following.

```sh
python -B intake.py "$RAW"
python -B timing.py "$RAW"
python -B rates.py "$RAW"
python -B tide.py "$RAW"
```

The scripts check results against the saved files. The [offline checks](../../../python/tests/test_buoy10_study.py)
exercise exclusions, lead cutoffs, the frozen decisions and sensitivity
to changes in later data. No raw catch table is distributed here.
