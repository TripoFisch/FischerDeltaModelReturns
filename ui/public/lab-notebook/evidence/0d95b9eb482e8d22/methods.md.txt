# What happened when we removed readings deliberately?

The [earlier forecasts](../bay_thermal_weeks_20261229/README.md) use daily highs sampled on the hour, with 24 hours ending at 08 UTC. They already rely on historical water series whose exact first publication times are unknown. All gap work uses those same measurements. A civil-time clock could shift which sample sits at a day edge. We retained the established clock for this sensitivity.

## One missed hour

We estimated the largest absolute first and second hourly differences from unflagged 2021 data. See [the fitted limits](fits.json). The [2022 tests](omissions-2022.json) concealed every individual slot in turn. For a slope limit S at a missing interior hour, the absent temperature must lie between the larger neighbor minus S and the smaller neighbor plus S. If only one neighbor occurs within that day, use it alone. We also tested curvature limits and intersecting both constraints. Empty intersections count against coverage. Conditioning on the observed maximum can reduce the entire interval for the daily high to a point, for example when an overnight reading could not have reached an observed afternoon high.

Of six methods only the maximum observed slope reached the required 99% coverage after deleting the highest reading in 2022. On that test it covered 676 of 679 removed peaks. Just six were considered narrow, and only four of those six were covered. The [lock](gap-choice.json) fixed that method and a separate four-neighbor quadratic reconstruction. An average error can conceal a bad omission at a particularly important hour.

| Deleted peak | Covered by slope limits | Error using retained maximum | Error using quadratic |
|---|---:|---:|---:|
| [2023](omissions-2023.json) | 634/638 | 0.084°C | 0.073°C |
| [2024](omissions-2024.json) | 701/702 | 0.040°C | 0.025°C |
| [2026](omissions-2026.json) | 655/656 | 0.064°C | 0.049°C |

Errors are absolute and averaged equally across thermometers. The linear interpolation cannot exceed the retained maximum. A day with two fitted harmonics can overshoot. A daily pattern estimated from 2021 and shifted by the mean residual was especially poor. No substituted high enters the forecast comparison. For a [2024 repeated omission](repeated-2024.json), the narrow rule accepted 191 of 566 complete weeks when using earlier gap clock times and zero when every actual high was removed. The [2026 repeated test](repeated-2026.json) accepted 109 of 403 and again zero in the worst case.

## Matched forecast tests

The conditional forecast history uses the midpoint of the allowable peak interval, subtracting the mean of available hours on that day. A trial uses the median of seven such increments on top of the prior predicted daily means. Another averages them, which is equivalent to first aligning each day by its own peak hour on complete data. We also damped changes halfway toward weekly persistence. A nonlinear alternative multiplied the change by its squared magnitude divided by that magnitude plus the squared noise scale. The noise scale was 0.1°C plus the median absolute day-to-day change over the week. Another candidate halved only changes opposing the last three versus first three days. The [2023 choice](chosen.json) fixed the model before the two later comparisons.

Forecast error is the square root of the mean of the individual thermometers' mean squared errors. The lower and upper bounds on its square use the closest and farthest point in the measured weekly range. The difference of two squared errors at the same target is linear in the target. Its extremes occur at interval endpoints. These tests condition on the prediction chosen at the midpoint of a historical gap. They are not a bound on all possible forecasts after refitting.

The earlier primary counts and scores reproduce exactly. On conditional cases the 0.05°C and 0.1°C cuts gave the same counts in both check years. The 2024 forecast lost at 15 cool endpoints under the 68°F screen. Moving the measured temperatures down 0.3°C would have produced 32 false alarms and 50 misses. Moving them up 0.3°C gives six false alarms and 82 misses. This illustrates threshold sensitivity. It cannot establish a bad gauge or a known uncertainty interval.

The simulated one-hour report delay was confined to the heating adjustment. Daily mean forecasts remained fixed and can use that hour. Do not describe these as earlier-available forecasts. Historical masking retained 249 of 343 available launch-site cases in 2024 and 183 of 256 in 2026. No new historical sensor value was written.
