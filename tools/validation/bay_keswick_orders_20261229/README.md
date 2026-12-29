# Forecasting Keswick discharge when a release schedule is unavailable

**A storage model improved the upper-river estimate in a new winter. That improvement did not reliably travel downstream.** Keep it as a research candidate. A frozen rule using seven days of predicted incoming water and changing storage space did better than holding the last river measurement. A simple fixed-limit rule failed. Neither changes live behavior.

## What happened at Keswick

Daily discharge RMSE is in cubic metres per second. Smaller errors mean closer agreement. Each row is compared with the last reading on exactly the same measured days.

| Comparison | Matched days | Last reading | Estimate | Week two, estimate | Day 14, estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, changing storage and drawdown | 303 | 111.16 | 54.94 | 47.46 | 55.00 |
| New starts, same frozen response | 68 | 94.24 | 50.11 | 48.77 | 66.01 |
| New starts, same response with a recent outlet-to-river correction | 68 | 94.24 | 49.83 | 50.96 | 68.00 |
| New starts, fixed storage reference and seven-day pressure | 68 | 94.24 | 185.14 | 151.54 | 130.81 |
| Later follow-up, drawdown plus held river during the gap | 82 | 88.58 | 50.63 | 51.05 | 60.26 |

The earlier forecasts have 164 distinct measured days. Six new January and February 2026 launches provide 82 of 84 possible daily observations covering 48 distinct dates. The previous day's river series was incomplete on January 31. The frozen drawdown estimate therefore covers five launches and five final days. On those same forecasts, held-flow RMSE was 116.89 in week two and 117.94 on day fourteen. All 68 matched river days had complete hourly support. An earlier-start embargo, a second daily processing delay and separate 5% flow perturbations left the overall gain intact. The later fallback experiment uses already opened outcomes.

The earlier gain depended on two large storms. The 90th percentile absolute error grew from 35.55 to 60.29. Of 42 days over the historical discharge threshold, the frozen drawdown estimate missed 12, with zero false alarms. On the six new starts it missed one of five on its 68 available days. The new panel had no upward change as large as the historical extreme-rise threshold. It mainly tests recession. The apparent hit count for earlier rapid rises also depends on rounding.

The nominal 80% band of the weather-driven discharge ensemble covered 17.6% of the 68 new matched daily readings. Adding historical relative flow changes raised coverage to 42.6% and covered three of five final days. A seemingly stronger conditional result omits elevated starts. This is insufficient for reliable event probabilities.

## How far the gain travelled

In the seven earlier rain-driven issues, replacing the held boundary with the changing storage response reduced three-gauge RMSE from 263.17 to 227.27. On the two difficult 2024 launches it reduced error from 280.03 to 129.57. NOAA's ensemble mean was 159.05 there, but its second week was considerably closer. The release estimate itself uses NOAA's Shasta forecast.

We also compared a version using NOAA tributaries with the agency's direct forecasts at Bend Bridge, Colusa and Wilkins Slough. This tests an alternative combination of supplied information.

| Same forecasts and observations | Paired gauge-days | Agency ensemble mean | Routed drawdown estimate |
| --- | ---: | ---: | ---: |
| Earlier launches | 873 | 213.9 | 190.2 |
| New launches | 165 | 172.2 | 174.4 |

The shorter deterministic forecasts also led on matched new days, 150.9 versus 157.8. Their files support nine full days. The ensemble and the research estimate extend to fourteen. Later experiments with tributary delays, shifted release timing, a handover between sources and shortened gauge history improved some results at Bend. Neither lower gauge showed a dependable gain. Additional high-flow winters, verified release receipts and a better treatment of downstream storage are still needed.

## Evidence

* [Sources, assumptions and equations](methods.md), [offline replay](reproduce.md), [checksums](receipts.json) and [selection lock](before.json).
* [Earlier scores](overall-development.json), [new scores](overall-challenge.json), [new observation controls](sensitivity-challenge.json) and [issue dependence](dependence-challenge.json).
* [Prior weather replay](weather.json), [new downstream comparison](propagation-challenge.json), [uncertainty](dispersion-challenge.json), [follow-up matched controls](bridge-challenge.json) and [rise precision](precision-development.json).
* Files ending in challenge retain the six-launch label even in later follow-ups. Only the calculations preserved in the lock are pre-opening predictions. The bridge, travel and precision studies were registered afterward.

