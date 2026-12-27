# What the Ballard Locks counts tell us about salmon passage

**A recent week of sockeye counts helped predict the next two
weeks in four historical seasons.** The error in the two-week total
fell from 8,741 fish holding the last count steady to 5,132 using
the recent week, assuming a three-day reporting delay. The adjusted
method still failed a test in 2017. The newer years did not pass the
data checks. Do not apply this result to current returns, Chinook,
fishing success or abundance on the spawning grounds.

The three studies were registered separately on December 27, 2026 UTC,
starting at `e769a47a8c9d7c9760d98f2b88f7ff90ee4ef1dd`. These are historical
calculations. There was no live Sturgeon count forecast.

## What fish did we actually observe?

[Washington state and the Muckleshoot Indian Tribe](https://wdfw.wa.gov/fishing/reports/counts/lake-washington)
monitor salmon entering the Lake Washington Ship Canal. For sockeye,
observers sample fixed periods at the locks and fishway. The reported
daily numbers estimate passage for a whole day. Counts can change
after publication. These are different from angler interviews or
final counts at spawning sites. The [watershed review](https://www.govlink.org/watersheds/8/pdf/LWGI_SalmonSyn123108.pdf#page=82)
describes passage routes, the traditional June 12–July 31 window,
later monitoring and the loss of fish between the locks and spawning
grounds.

The [first search](protocol.md) found a current daily table for
Chinook and coho, but no verified series of daily Chinook observations
covering enough earlier years. [Army Corps summaries](https://www.nws.usace.army.mil/Missions/Civil-Works/Locks-and-Dams/Chittenden-Locks/Fish-Counts/)
include weekly figures. The public search index exposed examples.
Direct retrieval returned HTTP 403. We did not turn those figures
into daily estimates. The [regional management plan](https://wdfw.wa.gov/sites/default/files/publications/02309/wdfw02309.pdf#page=222)
describes forecasting total Chinook returns using counts made
during the season. We found no competing 14-day daily passage forecast
for the same fish, route and dates. **Daily forecast comparison — N/A.**

The separate [sockeye study](sockeye.md) used the
[state chart data](https://pssp-count.wdfw-fish.us/salmon_counts_ballard.json).
The page labels the series as sockeye. In our capture, the chart
code labels the last nine years by subtracting each offset from the
display year. The feed carries seven additional earlier fields using
the same naming convention. Their years are inferred. We checked
them against published year totals. No current-season counts, agency
rolling averages or future annual totals enter the estimates. A web
search showed isolated recent examples. We did not score 2026.

## Which records agree?

The [historic inputs and checks](counts.json) contain 16 previous
seasons, source receipts, exact dates, explicit zeros and excluded
years. We compared **June 12–July 31** estimates with annual totals.
The state describes routine June–July sockeye counts. The watershed
review uses this interval and notes that counts can continue later.
We also retained sums including dates outside that span. The public
annual table does not specify identical cutoffs or revisions for
every year. A discrepancy identifies an unresolved difference.
It does not establish that either source is wrong.

| Season | Sum in the window | Published total | Difference |
| --- | ---: | ---: | ---: |
| 2010–15 and 2017–19 | Nine complete seasons | Matched within 10 fish each | −10 to +6 |
| 2016 | 21,537 | 58,583 | −37,046 |
| 2020 | 22,720 | 22,492 | +228 |
| 2021 | 35,341 | 36,618 | −1,277 |
| 2022 | 27,393 | 43,289 | −15,896 |
| 2023 | 21,688 | 23,901 | −2,213 |
| 2024 | 22,452 | 23,188 | −736 |
| 2025 | 15,004 | 17,881 | −2,877 |

The chart's 2022 series stops on July 19. Even 2020 missed the 1%
limit, by about three fish. Including dates outside the usual window
brought 2024 within 1%, but would change the comparison. **None of
the six newer years qualified.** The proposed modern test stopped.
We could not recover the daily publication history, effort logs or
methods for every individual year.

## Could the earlier counts predict the run?

We registered a [different historical question](replay.md) after
checking annual totals. We already knew the scale and coverage of
these runs. The quality screen itself used whole years. These are
exploratory results on older data, with no unseen season reserved
within this comparison.

The calendar averages 2010–14 by date and smooths over five days.
We tested 2015 and 2017–19. The calendar placed the first 10% of
passage on June 20, the midpoint on July 5 and 90% on July 19.
Average timing errors were 4.25, 1.75 and 3.00 days. An even
distribution over the season missed by 8.25, 1.25 and 5.50 days.
The calendar beat it at the ends but lost at the midpoint.

For the daily test, we forecast from June 25, July 2, July 9 and
July 16 in each later season. We scaled the calendar by the ratio
of counts over the latest available week to the expected count over
that same week. The multiplier could reach four. We allowed either
three or seven days for reporting. The [daily forecasts and errors](passage.json)
cover 16 starts, 224 estimates per method and delay, and 140 distinct
dates. Overlapping forecasts share some outcomes.

The table gives root mean square error in estimated fish per day.
Smaller is closer. The middle 80% gives the signed errors of the
adjusted calendar. Negative values mean too few fish predicted.

| Delay | Days | Hold | Calendar | Recent week | Middle 80% |
| --- | --- | ---: | ---: | ---: | --- |
| 3 days | 1–3 | 1,009 | 2,133 | 716 | −1,225 to +501 |
| 3 days | 4–7 | 897 | 2,229 | 806 | −636 to +596 |
| 3 days | 8–14 | 1,297 | 1,926 | 790 | −709 to +711 |
| 3 days | 14 | 1,250 | 1,618 | 539 | −786 to +778 |
| 7 days | 1–3 | 1,505 | 2,133 | 941 | −1,527 to +560 |
| 7 days | 4–7 | 1,658 | 2,229 | 857 | −898 to +735 |
| 7 days | 8–14 | 1,993 | 1,926 | 778 | −883 to +845 |
| 7 days | 14 | 1,934 | 1,618 | 495 | −845 to +845 |

Across the full fortnight, mean absolute errors in the total were
8,741 holding, 23,503 by calendar and 5,132 using the recent week
with a three-day delay. Individual adjusted errors ranged from
12,547 too few to 15,582 too many. With a seven-day delay the
corresponding errors were 15,630, 23,503 and 6,071. Individual
adjusted errors ranged from 13,419 too few to 18,809 too many.

**Why stop?** In 2017 at the shorter delay, second-week error was
1,350 fish per day with the adjustment versus 1,225 for the calendar,
10.23% worse. That exceeded the predeclared 10% limit. The seven-day
delay passed all its tests. We required both. Keep the operational
model unchanged. The first need is to reconcile recent dates, methods
and revisions with the original monitoring series.

## Reproduction

Use Python 3.13. From this directory run `python lock_passage.py`
for a complete offline check using `counts.json`. The [tests](../../../python/tests/test_ballard_passage.py)
verify the observation window, missing dates, year exclusions, cutoffs,
and both favorable and unfavorable results. For raw extraction run
`python lock_history.py CAPTURE` with the original public HTML,
chart file, chart labels and `fetch.jsonl` receipts named in
`counts.json`. The extraction reads only display dates and historical
year-offset fields from the chart. The original page rotates with each
season. Current downloads cannot substitute for the archived capture.
