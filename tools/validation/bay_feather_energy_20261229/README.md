# Which warm spells did the Feather River forecast miss?

The historical-summer approach missed **all eight warm daily means** on the newly acquired late-summer observations at Robinson Riffle. Holding the previous daily mean also missed all eight. The water actually crossed 17.5°C for six or more hours on 31 complete days. The new approach detected six of those days, missed 25 and raised three false alarms. Keeping yesterday's cycle detected 16, missed 15 and raised 11 false alarms. A better average error can still leave a poor warning.

These are lab-notebook experiments against physical water measurements. They do not change the live forecast. No independent issued water-temperature model was available for a matched comparison. The NOAA GEFS weather forecast was an input. See the [methods and sources](methods.md), [pre-opening lock](before.json) and [offline checks](reproduce.md).

## Fresh observations at the riffle

For each year we used four disjoint 14-day forecasts launched on August 3, August 17, August 31 and September 14. Errors below are in degrees Celsius. Root mean square error (RMSE) emphasizes larger misses. Mean absolute error (MAE) averages the size of a miss. A negative bias means too cold. Each year contributes 56 daily means but just four final days.

| Year and method | RMSE | MAE | Bias | 90% of absolute errors at or below | Day 14 RMSE |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 hold last hourly reading | 1.576 | 1.312 | −0.890 | 2.785 | 1.153 |
| 2024 hold last daily mean | 1.189 | 0.926 | −0.055 | 2.144 | 0.481 |
| 2024 thermal response | 1.318 | 1.051 | −0.700 | 2.084 | 1.114 |
| 2024 historical summers | 1.035 | 0.814 | −0.275 | 1.910 | 0.639 |
| 2026 hold last hourly reading | 1.577 | 1.230 | −0.825 | 2.921 | 2.264 |
| 2026 hold last daily mean | 1.599 | 1.269 | −0.937 | 2.875 | 2.185 |
| 2026 thermal response | 1.940 | 1.627 | −1.463 | 3.116 | 2.404 |
| 2026 historical summers | 1.620 | 1.288 | −0.990 | 2.800 | 2.202 |

The seven-day starting history selects five past summers by season, water temperature, change, release and storage. We preserve the current level and apply their average projected change. It improved 2024 mean errors, then lost to holding the last reading in 2026. Day 14 lost to the held daily mean both years. The [2024](overlap-2024.json) and [2026](overlap-2026.json) records include week two, equal date weighting, omissions of single episodes and verification perturbations.

The 2024 and 2026 [exposure](pair-events-2024.json) [records](pair-events-2026.json) contain 55 and 53 complete new days respectively. The six-hour comparison used hourly observations. On days with full quarter-hour series the two readings agreed on the event labels. Their daily mean discrepancies were 0.014°C and 0.035°C RMSE. Shared sensor faults can survive that check. Removing incomplete days and values within 0.3°C of 17.5°C still left two missed daily crossings each year.

## Did this transfer beyond one thermometer?

The first 39 starts each year reuse earlier measurements at four Feather River thermometers. These are **retrospective** checks with heavily overlapping windows. The earlier branch model is only available here. Each cell shows RMSE across all leads, then week two, then day 14.

| Year | Hold yesterday | Earlier branch blend | Thermal response | Historical pair |
| --- | --- | --- | --- | --- |
| 2023 development | 1.647 / 1.949 / 2.132 | 1.331 / 1.491 / 1.433 | 1.224 / 1.344 / 1.071 | 1.139 / 1.188 / 0.965 |
| 2024 | 0.972 / 1.095 / 1.098 | 0.769 / 0.843 / 0.797 | 0.711 / 0.767 / 0.733 | 0.863 / 0.929 / 0.792 |
| 2026 | 0.997 / 1.147 / 1.280 | 0.811 / 0.898 / 0.958 | 0.929 / 1.084 / 1.185 | 0.952 / 1.103 / 1.188 |

With five unchanged Sacramento sites included, the historical pair moved 2024 pooled RMSE from 0.662 to 0.711°C and 2026 from 0.616 to 0.698°C. Counting each measured day once or using the three disjoint early windows still favored the earlier branch blend over the historical pair both years. The pure thermal method improved 2024 but hurt Gridley especially in 2026, from 0.791 to 1.096°C. Only 34 of 43 Gridley starts had adequate initial data in 2026. Some recent-history arrays were empty in the interval diagnostic. These produce an undefined spread and no state-based interval for that start. No observation was filled to make it score.

## Why did the warning fail?

Across all four sites and complete hourly days, error in the predicted daily level accounted for 87.7% of hourly squared error in [2024](causes-2024.json) and 90.3% in [2026](causes-2026.json). Of 111 and 153 missed six-hour exposures at 17.5°C, 106 and 153 began from a daily mean below or equal to the screen at issue. Supplying the actual later mean would leave 23 and 45 misses. Supplying only the actual daily shape would leave 119 and 160. These diagnostic substitutions cannot be used as forecasts.

* Continuing recent warming when issued air also warms cut 2024 riffle RMSE from 0.833 to 0.796°C and raised false daily calls from 45 to 75. In 2026 error increased from 0.999 to 1.013°C and false calls rose from 17 to 46.
* An astronomical clear-sky adjustment improved the selected radiation subset from 1.124 to 1.066°C in [2024](light-2024.json) and 0.891 to 0.866°C in [2026](light-2026.json). Holding yesterday scored 0.678°C in 2026. Direct incoming shortwave gave 1.160 and 1.510°C. At 79,879,620 bytes the next required NOAA field would have breached the 80 MB radiation limit. We [excluded August 31, 2026](unsupported-20260831.json) from both solar tests. All air-only comparisons kept that launch. Eleven of 12 planned solar launches were complete.
* The observed heating lag varied with release. Passing the entire upstream cycle downstream did worse than retaining local timing. Changing daily extrema, adding evening memory or using shortwave lags could not repair the mean-temperature errors.
* The [2024](bounds-2024.json) and [2026](bounds-2026.json) pooled 80% intervals covered 84.4% and 83.4% of all common pairs. Day 14 coverage was 86.0% and 69.9%. The same pooled interval covered 78.6% and 57.1% of the fresh riffle observations. Intervals conditioned on recent variability improved pooled day 14 coverage to 84.3% and 81.7%, yet covered only 57.1% and 41.1% of fresh riffle days. In [2024](tails-2024.json) and [2026](tails-2026.json) recentering historical scenarios around the temperature forecast lowered annual event probability errors against deterministic calls, while still missing every newly observed daily crossing at a 50% decision threshold.

Keep the earlier method. The next physical question is how changes in managed release and mixing affect the starting thermal level. A test needs release timing, station location and representative cross-section measurements before treating a low reading as a sensor failure or a forecast error. The full development and transfer files retain unsuccessful methods, weather support, uncertainty, gauge flags and exposure counts at both reporting levels.
