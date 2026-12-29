# How much freshwater reaches San Francisco Bay?

**A shorter tide filter identified changes earlier.** On 66 simulated mornings the next day's estimated net discharge missed the four-channel measurement by 179.48 m³/s in root mean square terms. The usual 36-hour-lag filter missed by 196.64 m³/s. Most of the gain came in winter. In summer the new estimate was worse. One of the four inputs was entirely provisional, and the 14-day windows represented only two non-overlapping launches.

**The longer forecast remains a research question.** Over 895 simulated launches, a small blend reduced daily error against the revised water balance by 1.2%. It failed stricter comparisons against the seven-day fallback that the Bay runner actually uses in the absence of a network forecast. Leave the operational model unchanged.

[What each water series means](sources.md) · [Input receipts](sources.json) · [Full replay and array guide](reproduce.md) · [Offline numerical checks](checks.txt)

## First establish what the numbers mean

The [earlier Freeport experiment](../bay_shoal_20261229/water.md) showed why a Sacramento River gauge alone cannot measure outflow from the entire Delta. Here the forecasts have two different targets.

- DWR **Dayflow** is the retrospective freshwater account. It incorporates inflows, exports and local use. It excludes tidal and atmospheric fluctuations. This supports broader calendar coverage.
- A **four-channel proxy** adds the signed flows at Rio Vista, Threemile Slough, Jersey Point and Dutch Slough. It removes much of the astronomical tide. Real estuary storage and measurement uncertainty can still change the result.

CDEC's daily **DTO** is an input to Sturgeon's Bay extension. It is another estimate, derived in part from related data. Neither revised account is an independent competing model. The records have no historical receipt times for the forecaster. All issues below are **simulated from historical data**, with no verification of the original release vintage. No operational score changed.

### The clock and the gauge both matter

The [DTO adapter replay](comparison.json) returned all 1,004 daily labels from calendar 2021, 2023 and January through September 2024 without flags or duplicate clocks. Mean absolute difference from same-day Dayflow was 93.60 m³/s, equivalent to 14.33% of mean absolute Dayflow. Ten days disagreed on direction. On the same dates available at all five offsets, using the next DTO label would lower mean absolute difference from 93.71 to 73.71 m³/s. That would look ahead. The experiment leaves every label alone.

Of [226 differences above 100 m³/s](breaks.json), 18 were isolated between smaller differences on the two neighbouring dates. Clock definitions, physical storage or revised inputs could all matter. A single mismatch cannot identify bad hardware.

[Approved records alone](station-audit.json) supplied **zero** complete four-channel days. Dutch Slough provided no approved discharge. All Dutch Slough readings remained provisional. The first strict reporting script stopped while trying to write a missing mean as a number. Its follow-up recorded that unsupported value as null. No absent discharge became zero.

A [separate provisional experiment](sensitivity.json) excluded all estimated points, equipment flags and missing intervals. It recovered 86 complete days using fixed standard time, 85 with the civil clock, and 89 and 88 respectively when estimates were admitted. None passed the predeclared ten-percent low- and high-flow requirements. The table compares root mean square differences in m³/s with the centered four-channel proxy on fixed standard time.

| Averaging period | Complete windows | Non-overlapping | Revised Dayflow | DTO | Plain mean of the four raw discharges |
| --- | ---: | ---: | ---: | ---: | ---: |
| Day | 86 | 86 | 140.88 | 142.65 | 217.14 |
| Week | 58 | 11 | 119.69 | 77.01 | 128.10 |
| Fortnight | 30 | 5 | 120.15 | 68.34 | 12.81 |

These are comparisons of the **same historical periods**. The plain and filtered means share underlying measurements. Their agreement after averaging for two weeks reflects suppression of much of the tidal signal. It says nothing about forecast skill.

On individual days DTO had the smaller absolute error 45 times, by 58.70 m³/s on average. Dayflow was closer 41 times, by 56.74 m³/s on average. Excluding the whole provisional Dutch contribution as a stress test reversed the close daily RMS ordering, to 143.22 versus 142.82 m³/s. Its full omission is an extreme scenario, not a measurement error estimate.

## What a forecast could use

Simulated launches start at midnight UTC−8. A daily input must have ended, then waited two more days. For example a 10 July launch could use 7 July at the latest. The tests also repeat with zero and seven extra days. Training uses past DTO values only. Target days remain inside one calendar year. Previous-year observations may enter a later year's history where the archive is continuous.

The [first forecast test](outlook.json) tried a median, a damped trend and a search for nine earlier rises and falls. All fell short against the revised daily account. A [second experiment](drainage.json) treated flow above a trailing lower quartile as a reservoir, estimating its retention from earlier high-water days. That also fell short. Instead, a small ensemble learned how far to move from holding steady toward each of the four estimates. Each weight had to come from earlier DTO values already eligible on that lead's launch clock. The four partial moves were averaged.

The table gives daily RMS differences in m³/s over all 14 leads, with the two-day extra delay. Only dates available to every method enter.

| Calendar | Launches | Latest DTO | Median | Damped tendency | Nine analogues | Free drainage | Learned ensemble |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | 317 | 290.1 | 295.5 | 340.7 | 299.9 | 291.7 | 292.0 |
| 2023 | 317 | 701.0 | 733.3 | 724.7 | 667.1 | 699.4 | 696.8 |
| 2024 to September | 261 | 491.2 | 493.2 | 564.5 | 716.5 | 514.5 | 473.9 |
| All | 895 | 523.66 | 540.65 | 565.75 | 582.41 | 529.67 | 517.36 |

Across the 12,530 day comparisons, the ensemble won 6,468 by an average of 23.36 m³/s, lost 5,426 by 11.44 m³/s and tied 636. Overall mean absolute error fell from 249.02 to 241.91 m³/s. Day 14 RMS dropped from 641.93 to 631.36 m³/s. On 65 non-overlapping launches the RMS dropped from 538.73 to 531.49 m³/s. On the limited four-channel proxy it fell from 355.53 to 348.42 m³/s across 30 overlapping launches. A 28-day block resampling interval for the proxy included zero gain. Errors still depend on release vintages, sample season and missing observations.

### Does this improve the Bay runner?

The [extension_hours function](../../../python/fdmr_runner/bay.py) computes the **last week's average** and, where a connected network is available with adequate history, moves it with changes in the network forecast. The historical name of a helper cannot identify which network produced a local file. These experiments test only the fallback input.

We [captured the actual vector passed to the extension](week.json) at each simulated issue without a network or wind forecast. Every one of 775,965 values agreed with the expected weekly mean, including the joining hour. The post-source comparison uses days 3–14 exclusively. Against Dayflow, the ensemble scored 538.53 m³/s, better than the weekly fallback at 573.13 and the latest eligible DTO at 545.73. Yet the ensemble **lost on disjoint starts**, 556.4 versus 490.2 m³/s, and in 2021, 297.2 versus 282.6. The short provisional proxy also favoured the weekly fallback, 358.01 versus 368.90 m³/s. Keep both the existing fallback and the separate network forecast unchanged.

## A faster estimate from tidal measurements

Each first-day target uses information up to 36 hours after the reporting day. The latest admissible quarter-hourly sample precedes launch by at least three hours in the main test. About 14.6% of the first-day filter's weight and 0.093% of the second day's weight precede this cutoff. None of the observations contributing to days three through fourteen are known. We repeated the first-day comparison at zero and twelve hours of additional delay.

[Direct tide extrapolation](short.json) had trouble. Repeating the latest 99 quarter hours brought first-day RMS down from 213.68 to 209.66 m³/s. Holding the ordinary three-pass low-pass value already reached 196.64. A fitted six-frequency tide did worse. The [next experiment](early.json) aimed to cancel each tidal cycle instead of extrapolating the entire oscillation.

The new filter combines a current sample with two earlier samples bracketing half of each tidal period. For a pure sinusoid the weighted samples cancel, while a constant freshwater contribution passes unchanged. Cascading six such filters and a one-hour moving mean produced a 22.01-hour centroid delay, compared with the standard three-pass delay of 36.125 hours. That describes the filter. Actual publication delays are still unknown. Another estimate averaged the old three-pass value with the stale DTO. The table gives first-day RMS against the provisional proxy on 66 launches.

| Input age assumed | Daily filtered hold | Three-pass hold | Six-cycle cancellation | Half DTO, half three-pass |
| --- | ---: | ---: | ---: | ---: |
| No extra delay | 208.38 | 191.36 | 173.16 | 192.45 |
| Three hours | 213.68 | 196.64 | 179.48 | 196.18 |
| Twelve hours | 230.15 | 211.26 | 197.78 | 206.09 |

At three hours the shorter filter beat the daily hold on 33 dates by 100.63 m³/s and lost on the other 33 by 70.20 m³/s. Its winter RMS was 257.5 against 323.0. Its summer RMS was **112.9 against 110.1**. On those same summer dates its revised Dayflow comparison worsened to 122.8 against 97.0. The simple blend had the better summer result. The constrained random-walk projections failed the full first-day test.

Only 19 complete fortnight starts remained and just two were non-overlapping. On days 3–14, the shorter filter's RMS was 423.6 versus 440.1. Day 14 alone was 589.9 versus 607.5. Both the shorter filter and equal blend passed the original screening rules. Neither is ready for deployment. Independent approved records, additional seasons and real arrival timestamps are the next tests.
