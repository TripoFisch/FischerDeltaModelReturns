# The same conductivity correction did not work in both places

Delaying the predicted tide helped at Grant Line Canal. Splitting the signal across faster and slower paths helped at Rio Vista. Each beat DSM2 on the first two days at its own site. Neither approach cleared both sites, and DSM2 was still closer over all fourteen days. We changed no issued forecast.

## What the measurements show

Each cell below is root mean square error in µS/cm at a single station. Smaller is better. The first day includes 576 comparisons at each site across 24 starts on 14 publication dates. These reuse 328 distinct readings per station. The second day includes 551 comparisons and 327 distinct readings per station. The second-day column uses the separately registered trailing clock.

| Site and forecast | Day 1 | Day 2 | All 14 days |
| --- | ---: | ---: | ---: |
| Grant Line Canal as issued | 115.79 | 111.49 | 122.18 |
| Grant Line Canal with a half-hour delay | 113.96 | 108.93 | 121.18 |
| Grant Line Canal DSM2 | 115.12 | 110.56 | 120.94 |
| Rio Vista as issued | 113.44 | 122.49 | 140.75 |
| Rio Vista with split paths | 107.87 | 115.99 | 138.28 |
| Rio Vista DSM2 | 111.22 | 120.12 | 138.13 |

The two favorable results survived leaving out any one publication date on either day. A common rule failed. The split paths increased first-day error at Grant Line to 119.28. At Rio Vista the delay fell short of DSM2 and the benefit against Sturgeon disappeared when one date was left out.

On a separate subset with a recorded starting value, holding the last reading was a serious challenge. On day one at Rio Vista it missed by 39.53 against 114.52 with split paths across 456 comparisons. At Grant Line it missed by 240.43 against 109.67 with a delay across 528 comparisons.

## What was tested

[The main protocol](plan.md) fixes all constants and controls. We first generated alternatives from the Sturgeon forecast alone. We then reproduced the [original matched report](../delta_halfday_20261231/README.md), including 420 station and lead-day results and 67,679 pairs, and checked all 56,418 salt pairs on identical observation clocks. The two-week scores include unchanged later predictions.

* The delay and its opposite shift a 12.4206-hour wave by half an hour. Each 24-point fit estimates a constant, a linear trend and the sine and cosine terms together. It cannot distinguish tidal constituents in a single day.
* The path test mixes a direct signal with paths one radian of tidal time faster and slower. The storage test mixes a direct signal with a first-order delayed response. Both reduce the wave amplitude.
* The sharper front replaces the fraction between two endmembers by a cubic. We distribute the correction to its mean over intermediate values so the two endpoints stay fixed. No concentration becomes negative.

The first protocol abstained on the entire second day because the archive steps down from hourly targets to six-hour intervals after hour 48 of model time. Publication lag left fewer than 24 hourly points in the second lead day. The [companion protocol](clock.md) was recorded after counting hours and before comparing candidate errors. It takes the required one or two earlier points from the same issue and applies the change only to the available second-day targets. It preserves their arithmetic mean. No missing readings or forecast hours are filled.

## Results across the network

The storage test improved 18 of 23 conductivity records on day one. Its average station error fell from 397.19 to 392.48. It beat DSM2 at 16 sites against seven as issued. The median station error rose slightly from 49.88 to 49.94 and remained higher than DSM2 at 46.19. At Grant Line the storage test increased error to 117.60. Advancing the wave and sharpening the front increased the network average. The two marsh salinity records were checked separately in PSU.

These are changes to a station estimate derived from the published forecast. Equal mean concentration does not establish equal mass or flow-weighted salt flux. The timing of a flow reversal alone cannot tell us the timing of the concentration peak. Another test must use physically distinct channels and later forecast dates.

## Reproduce

Use the same frozen ledger, measurement database and dependencies as the [paired audit](../delta_halfday_20261231/README.md). From the repository root with a fresh output directory for each run, set the store path and run the following commands.

```sh
q=tools/validation/delta_tidal_shape_20261231
export PYTHONPATH="python:tools/validation:$q"
python -m pytest -q "$q/test_tidal_shape.py"
python "$q/grade_tidal.py" "$store" strict
python "$q/grade_tidal.py" "$store" trailing --trailing
```

The strict and trailing folders each contain four CSV files. The checks apply to unrounded values. Small differences in numerical libraries can affect the final digits.

* coverage.csv gives the hourly forecast and measurement support of every early station day.
* stations.csv records each station, period and alternative. The within column removes each issue-day mean signed error. Dense scores use only fully hourly forecasts and measurements. The on_hold and hold columns have identical support. A negative minimum gain after omitting a date means a loss on at least one such trial.
* totals.csv keeps equal-site averages separate from medians, point counts, and head-to-head wins. The count of distinct observations in stations.csv is per station and period. Forecasts sharing readings are dependent.
* screen.csv gives each predeclared test. One means a pass and zero means failure. The wrong-sign advance is always ineligible for replay.
