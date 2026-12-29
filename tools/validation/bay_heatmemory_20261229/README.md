# Can yesterday’s heat balance correct the next fortnight?

We tried to explain a seasonal failure. The previous water and air exchange model cooled well during the change of seasons and ran much too warm in summer. One new method estimates how much extra heating or cooling would have explained the **preceding** fortnight. It carries that balance into the next one.

Taking 15 eligible site and date pairs together, this reduced 14-day water temperature error from **1.146 to 0.865°C** relative to our earlier day-one air reference. It beat holding the latest water reading in 12 cases, the day-one model in 11 and the old slow exchange in 14. But the March 2017 San Francisco launch lost 0.720°C against the day-one method. The summer slough test still favours the earlier fortnight reference. Keep the new calculation for independent testing. There is no promotion.

## Which comparison is fair?

The correction needs an archived weather run covering the **previous** two weeks as well as the next run. We have two consecutive launches per month here. Only the latter can test this method. The 19,921 readings below come from the four launches at 00 UTC on 29 July 2016, 29 November 2016, 29 March 2017 and 29 July 2017. Alviso’s feeder gauge lacked enough history for July 2016. All scores here use the same water timestamps for every method.

The value is pooled root mean square error in °C. Lower is better. Day one and fortnight name the air anomaly references. Both predict all 14 days. Slow uses fixed heat exchange and water renewal. Corrected adds the previous energy residual. The last column instead estimates the residual sequentially with a seven-day memory.

| Matched subset | Hold | Day one | Fortnight | Slow | Corrected | Filter |
|---|---:|---:|---:|---:|---:|---:|
| All | 1.423 | 1.146 | 1.242 | 1.601 | 0.865 | 1.340 |
| Week two | 1.569 | 1.209 | 1.317 | 1.771 | 0.960 | 1.554 |
| San Francisco | 1.032 | 0.692 | 1.165 | 1.779 | 0.885 | 1.335 |
| Alameda | 1.107 | 0.749 | 1.206 | 1.152 | 0.498 | 0.885 |
| Alviso | 1.780 | 1.332 | 1.184 | 1.662 | 0.952 | 1.483 |
| Feeder | 1.681 | 1.674 | 1.447 | 1.779 | 1.078 | 1.621 |
| Sloughs in July | 2.028 | 1.334 | 0.675 | 1.858 | 1.029 | 1.653 |
| Sloughs in November and March | 1.487 | 1.594 | 1.618 | 1.597 | 0.992 | 1.457 |
| Piers in July | 0.939 | 0.614 | 0.795 | 1.709 | 0.572 | 1.121 |
| Piers in November and March | 1.190 | 0.817 | 1.484 | 1.238 | 0.838 | 1.139 |

The corrected estimate wins against day one in every leave-one-date-out comparison and on all nine sampling and weather variants. It reduces accumulated absolute hot, cold and above-24°C degree-hour error relative to day one, hold and slow. Against the fortnight reference it worsens the hot and above-24°C measures and loses one date omission. These exposure thresholds are diagnostics. No biological outcome or safety limit is inferred.

## What changed physically?

Use a two-metre heat capacity of 8.36 MJ/m²/K. Remove four fitted water harmonics from the preceding fortnight and take daily median temperatures. Between the first and last daily midpoints, estimate the rate of heat storage minus the mean atmospheric and replacement heat contributions. Weight the end days by half. The heat needed to reconcile this balance is a constant extra power in W/m². Add it to the forecast heat budget, with a ±150 W/m² bound. Incoming water still relaxes toward the prior background over 168 hours and the original daily and tidal cycles are restored.

- **The bound matters.** Both San Francisco summer powers exceeded the cooling limit, at −169 and −204 W/m². Without clipping, the pooled score rises to 0.913°C. Using the previous mean alone gives 0.895°C, the last eight days 0.935°C and a week of shrinkage 1.032°C. Applying the prior Golden Gate route to the correction gives 0.924°C. This rate absorbs multiple possible causes, including atmospheric bias, tidally varying mixing and omitted advection. The current data cannot distinguish them.
- **The sequential alternative.** A two-state filter updates water anomaly and unknown power from the prior daily water summaries. Carrying the last power forward reached 0.913°C. Relaxing power over seven days yielded 1.340°C, over three days 1.523°C. Halving or doubling the assumed thermometer error scale yielded 1.332 and 1.360°C. The posterior variance is conditional on working model assumptions.
- **When no previous weather exists.** On all 30 eligible cases, using the forecast's first day as local equilibrium reduced the day-one error from 1.382 to 1.325°C, compared with holding at 1.792°C. It lost 0.823°C at Alameda on 15 March 2017. Earlier Gate exchange retained 1.126°C overall. These 39,964 readings mix first and second launches. They cannot be compared directly to the table above.

## Evidence and scope

The three plans cover [the launch reference](heatmemory-anomaly-plan.md), [previous storage](heatmemory-closure-plan.md) and [sequential filtering](heatmemory-filter-plan.md). Inspect [all paired results](comparison.json) or [each site and launch](runs.json) with the [replay guide](reproduce.md). The GEFS control forecasts were generated retrospectively and sensor quality checks came from historical archives. Every water outcome was known from earlier experiments, although every prediction passed a target-hiding test. Four shared dates are insufficient to establish uncertainty or transfer. A new period with independently held readings is essential.
