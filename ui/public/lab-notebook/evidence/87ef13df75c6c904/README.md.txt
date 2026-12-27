# Did a better forecast of harbor temperature help predict striped bass encounters?

**Only a little in the first three days.** On 944 eligible boat trips,
407 anglers reported at least one striped bass. Our estimate based on
the calendar and forecast temperature expected 258, versus 256 if we
held the earlier water rating steady. Both missed most of the increase
since the earlier survey. Keep the fishing model unchanged.

These two tests were registered on 27 December 2026 UTC at
`22d54cfc9ffc6381be1101120cd405f5f053aca3`. The observations come from
[NOAA interviews](https://www.fisheries.noaa.gov/recreational-fishing-data/recreational-fishing-data-downloads).
We counted an angler's report of any striped bass, including releases.
The [boat screen](../hudson_bass_20261227/boats.md) includes individually
reported hook and line trips targeting striped bass in the Hudson and
Raritan estuary. It excludes shared catches, incomplete trips, 2020
and 2026. Neither the survey nor the model identifies where each
angler fished. No individual interview data are published here.

## Comparing the same anglers at every lead

[Two thermometers](../harbor_forecast_20261227/README.md) qualified
at 23 UTC. We [calculated a water forecast](protocol.md) for The
Battery and Sandy Hook independently, converted each temperature
to the existing rating and averaged those ratings. The comparison
held each station's previous 24-hour average steady. We applied
both regional ratings to the same monthly fishing calendar.

The rating for a local fishing date used the UTC water day with the
same name. Their hours differ. Each simulated start was at 23 UTC
one to fourteen calendar days earlier. Water inputs stopped two or
six hours before that start. We required both sites on all leads
and both delays, without requiring a future water observation.
The [coverage checks](coverage.json) retained 392 of 583 earlier
trips over 108 dates and 944 of 1,017 later trips over 169 dates.

The water model used 2010–19. Each alternative was scaled to match
the 102 encounters on those 392 trips in 2014–19. The test years
were 2021–25. Known earlier studies on this sample make it a
development check. Archive revisions and real delivery times are
unknown. No Sturgeon trip probability was issued. An external
trip forecast and holding the last published interview are both
N/A. Holding a water rating is a separate comparison.

| Delay | Days | Flat rate | Calendar | Held water rating | Forecast water rating | Expected encounters from forecast | Middle 80% of daily errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 h | 1–3 | 0.27448 | 0.27424 | 0.27331 | 0.27101 | 258.3 | −70.7 to +30.8 points |
| 2 h | 4–7 | 0.27448 | 0.27424 | 0.27176 | 0.27255 | 254.5 | −71.2 to +30.2 points |
| 2 h | 8–14 | 0.27448 | 0.27424 | 0.27543 | 0.27425 | 247.9 | −72.0 to +29.4 points |
| 6 h | 1–3 | 0.27448 | 0.27424 | 0.27379 | 0.27167 | 259.8 | −70.6 to +30.9 points |
| 6 h | 4–7 | 0.27448 | 0.27424 | 0.27183 | 0.27267 | 253.8 | −71.1 to +30.2 points |
| 6 h | 8–14 | 0.27448 | 0.27424 | 0.27573 | 0.27407 | 248.0 | −72.0 to +29.4 points |

The four scores are mean squared probability errors per interview
(Brier scores). Lower is better. The spread compares predicted and
observed fractions on individual dates in percentage points. Some
dates had very few anglers. Repeated predictions of one date add
no new fishing outcomes. With equal weight per date, the two-hour
trial scored 0.28495 against 0.28507 holding over days 1–3 and
0.28862 against 0.28421 in week two. The 2% improvement requirement
failed. On day 14 alone we expected 249 of the 407 encounters.
[Full results](scores.json) include each year, lead, weighting,
coverage and comparison. The temperature scores inside the forecast
and held blocks refer to their respective water inputs.

## What changed in the reports?

We [returned to the complete screened sample](mix.md) regardless of
thermometer availability. If an angler kept and released striped
bass, that trip counts once under kept. Release only means every
reported striped bass on that trip was released.

| Period | Eligible trips | Kept at least one | Release only | No striped bass | Fish released per hour |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014–19 | 583 | 46 | 96 | 441 | 0.148 |
| 2021–25 | 1,017 | 86 | 352 | 579 | 0.378 |

The share reporting bass rose by 18.71 percentage points. To check
whether it was simply a different mix of interviews, we gave both
periods common weights by interview state and month. We repeated
this with separate groups for trips under four hours and longer
trips. Both checks retained 534 earlier and 921 later trips.
We used the mean of each group's shares in the two periods.
The date comparison first gave equal weight to each date within
a group. The table shows later minus earlier in percentage points.

| Matched characteristics | Weight within group | Groups | Any bass | Kept | Release only |
| --- | --- | ---: | ---: | ---: | ---: |
| Month and state | Trip | 5 | +17.48 | −1.66 | +19.14 |
| Month and state | Date | 5 | +20.40 | −0.97 | +21.38 |
| Month, state and duration | Trip | 10 | +17.36 | −1.68 | +19.04 |
| Month, state and duration | Date | 10 | +21.55 | +0.63 | +20.92 |

**Release-only reports account for most of the rise within this
sample.** We cannot say how the whole fishery changed. The original
screen excluded 207 earlier and 707 later interviews for shared,
unknown or adjusted catches. Treating every one of these as either
a negative or a positive gives ranges of 18.0–44.2% earlier and
25.4–66.4% later. They overlap. These are extreme scenarios, not
estimated catches. [The group totals](mix.json) preserve the original
exclusions. No assumption about reporting, regulations, fish numbers
or individual success follows from this result.

## Reproduction

Run with the project Python packages and NumPy. Use the original
[NOAA files and receipt manifest](../hudson_bass_20261227/boat-monthly.json)
in SURVEY outside the repository. The first three commands rebuild
and verify the results, including the prior monthly totals. The last
two scripts can also check the saved aggregates without arguments.
See the [tests](../../../python/tests/test_harbor_encounters.py).

```sh
python forecast_region.py SURVEY
python score_interviews.py SURVEY
python interview_mix.py SURVEY
```
