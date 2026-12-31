# A smoother tide helped on later launches. How much did the channel map add?

A continuous mix of delay and storage reduced first-day conductivity error at both target sites. It also beat DSM2 on both early days there. The simpler storage response came close. Removing False River put storage alone slightly ahead, so we cannot credit channel shape for the improvement.

## The later comparison

We used 19 launches on ten dates from December 19 through December 28 UTC. These launches were later than those in the [timing test](../delta_tidal_shape_20261231/README.md). That study reported two-week aggregates that can include some of the same readings. This is a follow-up within one season.

The 25 records supplied 22,194 matching pairs at the agreed target and observation times. Each target station had 456 first-day pairs from 246 distinct readings and 437 second-day pairs from 244 readings. We scored the available second-day hours as defined in the [trailing clock protocol](../delta_tidal_shape_20261231/clock.md).

| Site and lead | Sturgeon as issued | Smooth rule | DSM2 | Last reading |
| --- | ---: | ---: | ---: | ---: |
| Grant Line Canal, day 1 | 136.22 | 133.40 | 136.65 | 213.68 |
| Grant Line Canal, day 2 | 135.48 | 133.33 | 135.86 | 221.66 |
| Rio Vista, day 1 | 214.13 | 204.02 | 211.31 | 172.09 |
| Rio Vista, day 2 | 231.97 | 219.19 | 228.43 | 183.95 |

Values are root mean square error in µS/cm. Both focus sites had captured starting values for all these comparisons. At Rio Vista simply holding that reading remained much closer. No result here measures day 14.

## The physical test

We used six earlier model states from August through November in the [DWR channel inventory](../bay_reaches_20261229/analogue-shape.csv). Median width was 117 m at Grant Line and 759 m at Rio Vista. The earlier inventory reconstructed sections from survey geometry and modeled water areas. These are approximate channel properties. They are not measurements of the flow at the sensor during a forecast.

The two threshold rules both classified these channels as broad because even Grant Line was above the network medians of 111 m width and 27.5 widths per depth. Both applied the split-path response, which increased error at Grant Line. The smooth rule placed the channel by its width-to-depth ratio among all 551 channels. At Grant Line the ratio ranked near the 55th percentile, and at Rio Vista near the 94th. These fractions set the weight on the storage response, with the remainder on the half-hour delay. No rule uses observed salt or fitting to later readings.

The historical forecast element did not agree with the configuration for every start at Prisoners Point and Montezuma Slough. The geometry rules retained the issued value for those cases. The control forecasts and uniform trial arms did not require geometric assignment. We separately checked the 15 conductivity sites with configuration agreement across every selected start.

## Scope of the gain

* Across 23 conductivity records, mean station error fell from 472.45 to 464.32 on day one and from 501.43 to 493.80 on day two. Wins against DSM2 rose from 14 to 16 on day one and from 12 to 13 on day two. Median error rose slightly on both days. The smooth rule beat holding at five sites on the first day and eleven on the second.
* The smooth rule qualified for another replay under the [predeclared tests](plan.md). Uniform storage also cleared the performance thresholds. It was a comparator. The two salinity sites had small reductions on average, and keeping the last reading beat the smooth rule at both.
* Removing any one publication date or one site preserved the network mean improvement against the issued model. Antioch and Emmaton accounted for about 93% of the day-one gain and 89% on day two. Removing them and the two focus sites left a 0.016 µS/cm increase on day one and a 0.213 µS/cm reduction on day two.
* The [additional stress test](stress.md) used exactly the same coverage for all variants. The smooth rule beat uniform storage by only 0.235 and 0.227 µS/cm on the two days. Without False River it lost by about 0.066 µS/cm on each day. Reversing the channel ranks also performed slightly better on day one when Emmaton was omitted.

We recommend testing the shared timing and storage response in an independent season and in a conservative salt transport calculation. The station correction is not an operational change.

## Reproduce

Use the original frozen ledger, measurement store, geometry inventory and region configuration from the study. Set the store path, use the repository root and choose a fresh output directory.

```sh
v=tools/validation
q="$v/delta_width_transfer_20261231"
export PYTHONPATH="python:$v:$q:$v/delta_tidal_shape_20261231"
python -m pytest -q "$q/test_width_rule.py"
python "$q/grade_width.py" "$store" later
python "$q/stress_width.py" "$store" later
```

The generated files can be compared with those in this directory.

* audit.json counts matching and skipped starts across physical records. Later starts in an occupied UTC half day cannot replace an earlier one.
* clock.csv records the publication time, forecast support and channel assignment for each station and lead day. An element-only assignment relies on a stable inventory order without a separate registration.
* stations.csv and totals.csv follow the earlier [score definitions](../delta_tidal_shape_20261231/README.md). Mapped counts show where a geometry rule could act. All records stay in the score.
* screen.csv keeps predeclared criteria separate from controls. The last column marks only registered geometry candidates eligible for further research.
* stress.csv gives the mean of station errors on the same coverage. A positive difference in the last columns favors the smooth rule.
