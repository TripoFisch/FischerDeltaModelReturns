# How many Chinook did anglers keep at Buoy 10?

Adding the expected number of returning salmon to the tide estimate
lowered the overall Washington error by about a fifth. **It got two
of four summers wrong in the other direction.** In Oregon the change
passed all four summers. Counts from the two states can differ even
on the same fishing dates.

These are historical tests for August 1–21. The outcome is retained
Chinook per 100 reported anglers or estimated trips. A daily rate
cannot tell us whether an individual angler will hook a salmon. We
have no comparable issued daily fishing forecast and no reliable time
for holding the last fishing report forward. Both comparisons are N/A.
Keep this rule out of the live display.

## How close did we get?

The Washington reports cover 75 dates and 10,163 anglers in 2023–26.
They recorded 2,418 kept Chinook. We estimated each date using what
could have been known one to fourteen days earlier. The tidal part
uses earlier observations from Astoria. The annual part uses state
estimates made months before people went fishing. No current-season
catches entered any estimate.

The table shows root mean square errors in retained Chinook per 100
anglers, weighted by the number of reported anglers. Low is good.
The last column gives the middle 80% of signed daily errors with the
salmon input, giving each date at a given lead the same weight.
Positive means the estimate was too high.

| Days ahead | August average | Weekly average | Tide | Tide recalibrated | Tide and salmon | Daily error range |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 12.57 | 12.82 | 11.85 | 12.99 | 9.39 | −13.12 to +10.12 |
| 2–5 | 12.57 | 12.82 | 11.81 | 12.94 | 9.41 | −12.79 to +10.52 |
| 6–10 | 12.57 | 12.82 | 11.84 | 12.94 | 9.47 | −13.05 to +10.84 |
| 11–14 | 12.57 | 12.82 | 11.96 | 13.13 | 9.57 | −13.71 to +10.64 |
| 14 alone | 12.57 | 12.82 | 12.08 | 13.23 | 9.69 | −13.33 to +10.20 |

On day 14 the earlier tide rule's range was −20.85 to +6.76. The
new range was narrower but shifted upward. Average error was only
+0.22. Overestimates in some years offset underestimates in others.
The [full results](rates.json) show every lead, average absolute
miss, year and denominator. Reusing dates at different leads does
not increase the number of independent trips.

## Why the overall result is misleading

Each row compares methods on the same dates within the same report.
Rates are fish kept per 100 units of effort. These errors cover days
11–14. The final column is the average signed error with salmon.
Oregon used sampled anglers in 2024 and estimated trips in the
other reports. Its results stay separate.

| Report | Dates | Effort | Actual rate | Tide error | Recalibrated | With salmon | Average miss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Washington 2023 | 20 | 2,942 anglers | 15.02 | 6.02 | 5.17 | 7.50 | +5.03 |
| Washington 2024 | 14 | 1,445 anglers | 13.15 | 5.50 | 3.89 | 7.48 | +6.26 |
| Washington 2025 | 20 | 2,875 anglers | 27.27 | 11.05 | 12.85 | 7.84 | +1.05 |
| Washington 2026 | 21 | 2,901 anglers | 34.54 | 18.13 | 20.13 | 13.22 | −8.31 |
| Oregon 2023 | 20 | 33,991 trips | 25.69 | 10.60 | 12.24 | 9.17 | −5.16 |
| Oregon 2024 | 21 | 8,288 anglers | 23.00 | 7.48 | 9.16 | 6.13 | −2.42 |
| Oregon 2025 | 21 | 30,133 trips | 37.73 | 20.05 | 22.32 | 11.77 | −8.74 |
| Oregon 2026 | 21 | 37,927 trips | 45.65 | 27.40 | 29.70 | 21.14 | −18.91 |

The [predeclared test](return-rate.md) required at least three
Washington wins in four summers with no loss over 10%. Only 2025
and 2026 improved. Each earlier loss exceeded 10%. In Oregon all
four reports passed the daily and lead-group requirements, but even
in 2026 the estimate was low by nearly 19 fish per 100 trips at long
leads. The two states sample the same fishery, so a win in Oregon
provides limited independent evidence.

We first reproduced the [Washington tide model](../buoy10_20261227/README.md)
and the [earlier Oregon transfer](../buoy10_confirmation_20261227/README.md).
The tide slopes and calendar levels use 2014–19 reports. On 83
dates with 13,967 reported Washington anglers in 2018–22, we
estimated a single multiplier per lead to match total retained fish.
One control changed only that multiplier. The trial multiplies the
tidal estimate by that year's expected run before fitting the
multiplier. No rule was fitted to 2023–26. Previously reviewed outcomes
and revised records make this a replay, with no independent holdout.

## Do the two states disagree because they sampled different days?

In a [separate check](paired.md) we compared the
[Washington counts](https://wdfw.wa.gov/fishing/reports/creel/buoy10)
and [Oregon reports](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/columbia.asp)
on common dates. Only [Oregon 2024](https://www.dfw.state.or.us/fish/OSCRP/CRM/sport_fishery_updates/docs/B10_2024.pdf)
counts sampled anglers for this comparison. We gave each day one
vote. On the same 14 days in 2024 Washington averaged 12.01 kept
fish per 100 anglers and Oregon 21.81. The Oregon rate was higher
on 12 days. The median difference was 7.61, with the middle 80%
from −0.01 to +21.61. Leaving out any single date left a mean
difference of 8.67 to 10.62.

The methods still ranked differently. Washington's days 11–14 error
rose from 5.25 to 6.92 with the expected return. Oregon's fell from
8.88 to 7.24. [All four matched samples](paired.json) retain the
weeks and the other years with their own units. The disagreement
survived matching dates and weighting. We need to identify which
boats, places and retention rules each report represents before
assigning a difference to the fish or changing advice.

## Which salmon forecasts were actually available?

The [original source screen](protocol.md) failed. We could verify
only two of the six required early summers. We found no consistent
all-stock spring number for 2014–17 in the material checked.
The [joint fall reports](https://www.dfw.state.or.us/fish/oscrp/crm/joint_staff_reports_archive.asp)
for 2014–25 were dated in July or September, after the June cutoff.
The [2026 joint fall report](https://wdfw.wa.gov/sites/default/files/2026-07/2026-or-wa-fall-joint-staff-report.pdf)
also appeared in July. We checked its listing and excluded it.

The [Pacific Fishery Management Council](https://www.pcouncil.org/salmon-management-documents/)
gives five major stock groups in table I-1 of Preseason Report I.
Those figures omit some stocks. In 2016 one chapter reported 89,600
Spring Creek Hatchery fish, another 89,500. The archived 2023 edition
was amended in 2024. We used none of the Council figures in the test.

For the shorter study we verified all seven state stock groups in
[Washington’s planning materials](https://wdfw.wa.gov/about/advisory/crrfag).
Snake River wild fish already count in upriver brights. The
[2023 forecast](https://wdfw.wa.gov/sites/default/files/2023-02/2023-columbia-river-fall-chinook-february-forecast.pdf)
specifies the river mouth. We kept the preliminary estimate used
to plan the season in every year.

| Spring forecast | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Adult fall Chinook, thousands | 365.6 | 340.4 | 431.0 | 580.8 | 484.9 | 547.4 | 547.8 | 718.0 | 651.3 |

Later forecasts can differ. Oregon reported
[420,400 in May 2020](https://www.dfw.state.or.us/news/2020/05_May/051920.asp)
and [736,200 in June 2025](https://www.dfw.state.or.us/news/2025/06_Jun/060325.asp).
Neither later figure enters the calculation. These are forecasts of
adults reaching the river, a different quantity from anglers' catch.

## Reproduce the checks

All three studies registered December 27 UTC on
`c0992092dba56e9cf40cfc0ba4414fa82eaa43da`. Use Python 3.11 or
later with the project dependencies, lxml and pypdf. From this
directory run the following commands without arguments to verify
the archived summaries. For a full replay add the archive directories.

```sh
python -B return_sources.py "$PLANS"
python -B return_rates.py "$BUOY10"
python -B paired_reports.py "$BUOY10"
```

PLANS contains the files listed in [support.json](support.json),
with the original receipt objects under sources as lines of
`fetch.jsonl`. The PDF packet for 2025 has an embedded table image
on page 4. We checked its values by hand and verify the image digest
with pypdf 6.16.1 and Pillow. In the 2018 packet the last digit of
`3,700³` marks a footnote. BUOY10 is the earlier archive including
the original, already evaluated 2026 confirmation files. Dates
printed in the reports and file creation metadata identify the
preseason versions. We do not have exact historical delivery times.
Future downloads may differ. No raw catch records are distributed.
See the [offline checks](../../../python/tests/test_buoy10_returns.py).
