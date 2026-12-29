# Independent June temperature tests at two Bay piers

The earlier heat-budget correction helped on both available launches. **Two of the four requested station and year pairs were unavailable.** We cannot tell whether site, year or both explain the difference between these two results.

The experiment uses 14 prior days of water temperature and archived weather forecasts, without any measured weather after launch. All equations and choices were frozen before opening new thermometer records. The GEFS fields are operational archive products with publication evidence before the chosen cutoffs. The Sturgeon values are reconstructed forecasts. The water archive cannot establish the exact time each measurement or final quality flag first reached a user.

## Temperature error in °C

The metric is the square root of total squared error divided by matched readings. Lower is better. Both 14-day launches were at 06 UTC on 9 June. Day one and fortnight name two earlier ways of referencing the predicted air-temperature swings. Corrected is the primary balance experiment. The last column is the earlier filter with marine exchange along a modelled tidal route.

| Place and year | Readings | Hold latest | Day one | Fortnight | Slow exchange | Gate alone | Corrected | Filter and Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| San Francisco 2023 | 1,344 | 0.812 | 0.599 | 0.824 | 1.349 | 0.546 | 0.575 | 0.549 |
| Alameda 2023 | Unavailable | — | — | — | — | — | — | — |
| San Francisco 2024 | Unavailable | — | — | — | — | — | — | — |
| Alameda 2024 | 1,343 | 0.869 | 0.620 | 0.832 | 1.155 | 0.625 | 0.584 | 0.550 |
| Pooled | 2,687 | 0.841 | 0.610 | 0.828 | 1.255 | 0.587 | 0.580 | 0.549 |
| Week two only | 1,344 | 0.986 | 0.728 | 1.004 | 1.211 | 0.602 | 0.667 | 0.626 |

The [previous energy balance](../bay_heatmemory_20261229/README.md) estimated cooling of 86.2 W/m² at San Francisco and 87.1 W/m² at Alameda from the prior two weeks alone. With that extra cooling the day-one error fell by 0.023 and 0.036°C. The pooled sign held against the day-one method across all 13 supported views of the data. The weakest paired margin was about 0.003°C under harmonic completion of the missing air temperatures. The inferred improvement is too small and the record too short to establish sensor-level certainty. Combined hot-tail exposure error fell from 77.5 to 51.4 degree-hours, cold exposure was unchanged at 3.5 and the above-24°C error was zero throughout those comparisons.

**No promotion.** The preregistered four-case check failed. The filter and Gate result is encouraging but this variant lost to the day-one method in the earlier 2016–17 comparison. The Gate-only method still led in San Francisco and in week two. The simple seven-day filter without coastal exchange scored 0.842°C, slightly worse than holding the latest water temperature. Test the whole set on periods with measurements at both gauges.

## How the comparison was protected

- Four [weather issues](issued.json) supplied 2 m temperatures directly over the pier coordinates. Each station sits within the same half-degree GEFS tile, with different bilinear weights. These existing files cover three of the four six-hour forecast times each day. The 12 UTC gap was interpolated from the same issue. The [replay guide](reproduce.md) records the calendar and all alternatives. Reconstructing the 12 UTC values is a source of weather uncertainty.
- Four [water requests](water.json) succeeded as HTTP responses. Two contained explicit no-data messages. The original reader stopped at the first missing metadata key. The [separate support test](piertrial-support-plan.md) retained both failures as empty cases. No other dates or gauges were substituted.
- The [reading inventory](inventory.json), [complete comparison](scores.json) and [individual records](transfer.json) keep missing windows and adverse cases. A three-hour cutoff failed the one-hour freshness rule everywhere. We retain this as missing support. Hiding the future temperatures left every predicted trace unchanged. The prior 2016–17 results are outside the new scores.

These experiments compare reconstructed water temperatures against measurements and earlier methods. They do not establish an advantage over another agency's issued water forecast.
