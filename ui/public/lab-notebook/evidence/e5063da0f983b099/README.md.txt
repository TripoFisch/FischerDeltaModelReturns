# What if the tide is right and the catch is wrong?

At Buoy 10, a tide estimate that had helped in six Washington summers
missed the required improvement in the next one. **Keep it out of the
fishing display.** In August 2026 the estimate was too low by about 15
kept Chinook per 100 reported Washington anglers and 26 per 100 estimated
Oregon trips at the longest leads. Better predictions of daily water
level range left a large gap in the number of fish retained.

## How far off were the estimates?

Each number is the root mean square error in kept Chinook per 100 anglers
or trips, weighted by the day's effort. A miss of ten fish per 100 is an
error of 0.10 retained fish per person or trip. Lower errors are better.
The two calendar estimates are constant across leads. The last four columns
add the predicted daily tide range to the weekly estimate. A lead counts
full days from local midnight to the **start** of the target day.

| Report | Eligible days | Effort | August alone | By week | Tide 1 day | 2–5 | 6–10 | 11–14 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Washington 2026 | 21 | 2,901 reported anglers | 18.49 | 18.98 | 17.90 | 17.86 | 17.93 | 18.13 |
| Oregon 2023 | 20 | 33,991 estimated trips | 10.29 | 10.29 | 10.36 | 10.43 | 10.44 | 10.60 |
| Oregon 2024 | 21 | 8,288 sampled anglers | 8.83 | 8.89 | 6.94 | 6.97 | 7.02 | 7.48 |
| Oregon 2025 | 21 | 30,133 estimated trips | 21.51 | 20.98 | 19.97 | 19.83 | 19.83 | 20.05 |
| Oregon 2026 | 21 | 37,927 estimated trips | 28.20 | 28.34 | 27.28 | 27.18 | 27.20 | 27.40 |

**Washington confirmation.** The [Washington report](https://wdfw.wa.gov/fishing/reports/creel/buoy10)
covered August 1–21. One date used a different punctuation mark, which we
standardized before matching it. The tide estimate lowered error by about
2–3.4% compared with the stronger calendar. All four bands missed the
[5% requirement](protocol.md). For days 11–14 the median absolute miss
was 15.79 fish per 100, the worst 34.98. The signed error averaged −14.94
after accounting for effort. Leaving out any one date still failed the test.

**Oregon transfer.** We kept each [Oregon report](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/columbia.asp)
separate. August 21, 2023 had zero effort and was excluded. Only 2024,
the year reporting sampled anglers, passed. The estimate was worse than
both calendars in 2023. In 2025 it narrowly missed the target at the
shortest and longest leads. In [2026](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/docs/B10_2026.pdf)
the days 11–14 median absolute miss was 27.48 per 100 trips and the
worst 46.81. Leaving out any single date preserved each year's decision.
The [transfer test](oregon.md) required four passes.

## What the water check tells us

Using heights from [NOAA Astoria](https://tidesandcurrents.noaa.gov/stationhome.html?id=9439040)
available by measurement time before each nominal issue, the tide calculation
beat carrying forward the last complete daily range at all 14 leads in 2023
and 2024, and at 13 leads in 2025 and 2026. In 2025 it lost narrowly at
day 1 (25.99 versus 25.96 cm). In 2026 it lost at day 13 (33.7 versus
32.9 cm). All four water checks passed. This measures the daily difference
between the highest and lowest hourly readings at one gauge. It does
not establish current speed or the timing of a bite.

The catch test used the same [2014–19 Washington fit](../buoy10_20261227/tide-catch.md)
at every site and no new fitting. Predicted tides can vary within a week.
They cannot identify how many fish reach the estuary that summer. A separate
test could check whether a dated, independent estimate of returning fish
helps with the large differences between years. Changes in effort, rules,
sampling and fish availability can all affect retention. No cause can be
assigned here. The two reports can cover the same fishery. Dates repeat
across leads, so the counts in the table are the relevant sample sizes.

These historical checks used revised observations. We have no original
issued fishing forecast, comparable competitor, or record of exactly when
earlier catches became available to hold forward. Results have no bearing
on access, catch limits or a particular angler's chance of success.

## Reproduce the comparison

Revision 655be17056a5ff3effa822545798df178f2385a2. Follow the [earlier archive instructions](../buoy10_20261227/README.md).
The earlier [intake](../buoy10_20261227/inventory.json) includes the
Washington page. The earlier [water data](../buoy10_20261227/tide.json)
include the training inputs. Add the two files and fetch.jsonl records
under captures in [the results](results.json), preserving source names,
retrieval seconds and checksums. Fetches at later dates may differ.
Run from this directory with the same dependencies and the original
archive under RAW.

```sh
python -B verify.py "$RAW"
```

The [check](verify.py) verifies prior receipts and recreates the calendar
rates and all 14 slopes before applying them. The saved results include
each lead, spread, effort and the unweighted errors. The [offline tests](../../../python/tests/test_buoy10_confirmation.py)
check the decisions and compare the two implementations of the rule.
No raw daily catch data are included.
