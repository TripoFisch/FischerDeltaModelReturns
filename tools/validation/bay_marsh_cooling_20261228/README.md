# How much seasonal cooling transfers into the marsh?

Three experiments registered December 28, 2026 UTC. Reuse the [25 daily starts](../bay_mallard_outlook_20261228/README.md), [annual curve](../bay_thermal_year_20261227/README.md) and measured water temperatures from October 26 through December 3. At each 08 UTC start, take eligible interior Delta thermometers, exclude the target and require at least three donors. Give each one vote in the median **change** in fitted temperature over the forecast horizon. Keep the target station's local temperature as the starting level.

None of the starts could be verified with historical delivery times. The results use data through issue by measurement time. Neither DSM2 nor the full current solver had corresponding forecasts on all 25 clocks. These are station estimates on one autumn. No published input changed.

## Daily mean temperature RMS errors in °C

| Site | Lead | Hold | Prior 25 hours | Seasonal change on last reading | Seasonal change on prior mean |
| --- | --- | ---: | ---: | ---: | ---: |
| First Mallard | All | 1.441 | 1.640 | 1.151 | 1.170 |
| Second Mallard | All | 1.215 | 1.348 | 0.992 | 0.877 |
| First Mallard | Week two | 1.835 | 2.046 | 1.411 | 1.404 |
| Second Mallard | Week two | 1.519 | 1.688 | 1.171 | 1.045 |
| First Mallard | Day 14 | 2.117 | 2.255 | 1.528 | 1.371 |
| Second Mallard | Day 14 | 1.774 | 1.876 | 1.286 | 0.998 |

All 25 starts per site covered all 14 days. On day 14 the 90th percentile absolute error dropped from 3.46 to 2.27 °C and 2.86 to 1.65 °C using the adjusted mean. Both adjustments also won overall on each of two disjoint starts, October 26 and November 9. The short end still costs accuracy. On days 3–5 at First Mallard, the adjusted mean lost 0.848 versus 0.798 °C for holding. On days 1–2 the adjusted last reading lost 0.712 versus 0.478 °C for the unadjusted mean. Neither clears all the registered tests.

## The cold days

All 40 failures of the earlier green sturgeon input screen came from temperature alone. These pairs repeat the same three actual days at First Mallard and one at Second. Using the adjusted mean still missed all 40. Adjusting the last reading detected one Second Mallard pair and generated five false alarms at First and ten at Second. Too few distinct outside days support the proposed check. The water temperature error is improving without a reliable crossing warning. Fish occurrence and angling success were never tested.

## Other waterways

The target station was never its own donor. On 1,445 interior station-days the adjusted last reading reduced RMS from 1.505 to 0.978 °C. For the six river inputs on 1,800 station-days it reduced RMS from 1.493 to 1.042. Week two improved from 1.952 to 1.239 and 1.904 to 1.282. Day 14 improved from 2.286 to 1.318 and 2.128 to 1.293. Every site with pairs gained overall, but OH4 had no eligible start, BDL had nine and FPT eight. The strict hourly history screen favors continuous thermometers. Retain the estimates for further research and preserve the public defaults.

## Reproduction

On base Sturgeon 2.1.2 `511623e1969e0cfd3aa880995c5d1310c82f4379` and the earlier local studies, use `PYTHONPATH=python python -B tools/validation/bay_marsh_cooling_20261228/verify.py` and `python -B -m pytest -q tools/validation/bay_marsh_cooling_20261228/test_cooling.py` in the model directory. Source and evidence hashes are stored in the result files. Both machines reproduced the scores. Initial synthetic checks exposed a pre-epoch test clock and an import collision with the harbor suite. Isolating imports and using a positive receipt clock fixed the fixtures without changing the scores. Both machines passed 97 checks including harbor and Puget Sound. Guest elapsed time was 11 seconds, peak memory 105,775,104 bytes.
