# Does recent water temperature help explain striped bass encounters?

**Only slightly in the middle of the forecast, and the earlier average
still did better.** In the 997 later interviews with adequate thermometer
coverage, 428 anglers reported striped bass. Applying the calendar and
recent temperature ratings to that sample gave about 241 expected
encounters. The calendar alone gave 240 and a constant earlier rate
gave 242. None captured how much the encounter rate had risen.

This was a registered [historical test](protocol.md) on December 27,
2026 UTC at `11c863166e44e9f8962b2b91627f192134bc7b5d`.
Sturgeon had issued no such trip probabilities. The [calendar study](../hudson_bass_20261227/README.md)
had already established the overall rise and the calendar's shortfall.
We tested the additional information in water conditions at each lead.
**Keep the fishing model unchanged.**

## What we knew before each date

Each day we took the previous 24 hours of [archived hourly water
temperatures](../harbor_heat_20261227/stations.json) ending two hours
before 04 UTC. We repeated the test with six hours of delay. Both cutoffs
are before local fishing starts on the target date. Day 1 means that
local date, day 14 means 13 calendar days later. We held the starting
temperature signal for each outlook. The source archive can be revised,
and historical arrival times are unknown.

The Battery, Bergen Point and Sandy Hook each needed 20 measured hours
to contribute. We applied the [striped bass temperature bands](../../../regions/ny-harbor/fishing.toml)
at each station, then averaged the ratings of at least two. This describes
the harbor on a date. We do not know where individual anglers fished.
Depending on lead and delay, the stations disagreed on 22 to 37 of the
186 later fishing dates. At least one gave a reduced rating on 47 to 62
dates. [Coverage by year and station](coverage.json) passed at all leads.

## Which fishing trips count?

We used [NOAA interviews](https://www.fisheries.noaa.gov/recreational-fishing-data/recreational-fishing-data-downloads)
in the Hudson and Raritan estuary. The [selection rules](../hudson_bass_20261227/boats.md)
require an individually reported private or rental boat trip targeting
striped bass. Any reported striped bass, kept or released, counts as
an encounter. Some anglers shared a date or a boat. Each date had to
qualify at all 14 leads and both delays. No 2020 or 2026 trips entered
the test.

| Period | Eligible interviews / original | Fishing dates | Encounters | Observed rate |
| --- | ---: | ---: | ---: | ---: |
| 2014–19, set the scale | 556 / 583 | 157 | 135 | 24.3% |
| 2021–25, check the estimates | 997 / 1,017 | 186 | 428 | 42.9% |

Each method got the same overall encounter rate for the earlier sample.
One used it year round. One varied it according to the model calendar.
One combined the calendar with the regional temperature signal. We froze
all multipliers before comparing the later dates. Timing, location,
survey selection and reporting may all affect the change. This study
cannot estimate abundance or the chances of success on a particular trip.

## Did the temperature signal reduce errors?

Brier score is the average squared difference between an estimated
probability and the actual zero or one. Smaller is better. The first
three columns weight every interview equally. The last two give each
fishing date equal weight. The corresponding flat score per date was
0.29176 throughout. Repeated forecasts of a date provide no new catch
observations.

| Delay | Days ahead | Flat | Calendar | With heat | Calendar by date | With heat by date |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 h | 1–3 | 0.27978 | 0.28133 | 0.28166 | 0.29821 | 0.29799 |
| 2 h | 4–7 | 0.27978 | 0.28133 | 0.28029 | 0.29821 | 0.29706 |
| 2 h | 8–14 | 0.27978 | 0.28133 | 0.28318 | 0.29821 | 0.29692 |
| 6 h | 1–3 | 0.27978 | 0.28133 | 0.28189 | 0.29821 | 0.29834 |
| 6 h | 4–7 | 0.27978 | 0.28133 | 0.28031 | 0.29821 | 0.29689 |
| 6 h | 8–14 | 0.27978 | 0.28133 | 0.28358 | 0.29821 | 0.29750 |

At the two-hour delay the middle 80% of daily rate errors ranged from
−73 to +27 percentage points on day 1 and −77 to +29 on day 14. Days
with very few interviews yield extreme rates. These are past differences
from reported outcomes. They are unsuitable as uncertainty limits for
an individual angler. With either delay, the heat calculation beat the
flat rate in only one of five later years in week two by interview.
[All 14 leads, five years and acceptance checks](scores.json) retain
the adverse results.

**Holding the last interview and other forecasts are both N/A.**
We cannot verify when interviews became available or match a competing
trip forecast. The constant rate uses the earlier sample. This test
does not establish that temperature is unimportant. It rejects using
one persistent harbor-wide adjustment to fix the calendar here.

## Reproduction

Use Python 3.11 or newer, NumPy and the repository Python packages.
From this directory the first command checks aggregate scores, dates,
lead bands, annual totals and decisions. The next two require the
original [survey downloads and receipts](../hudson_bass_20261227/boat-monthly.json)
with the original names and fetch.jsonl. Keep raw interviews outside Git.

```sh
python regional_trip.py
python harbor_signal.py SURVEY
python regional_trip.py SURVEY
```

The reader verifies the complete original monthly counts and exclusions
before combining day totals with prior conditions. Only aggregates leave
memory. The [offline tests](../../../python/tests/test_hudson_bass_heat.py)
also check missing readings, future cutoffs, calibration and date weights.
