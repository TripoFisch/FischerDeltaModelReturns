# Do the two separate improvements work together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-combine-20261229.html) · Joint intake and daily exposure trial · 2026-12-29 · completed

Combining in-transit water with the recent hourly pattern reduced all three temperature errors in both years.

## Question

Can older water at launch and the recent daily pattern improve both mean and hourly temperature?

## Method

Compare the previous mean and cycle, the bounded inlet treatment, the measured-only water correction, the median daily cycle and their combination. Keep the original air forecast, measured support and weather chronology. Also test delaying the planned changes, restoring only incomplete cycles and using the fitted daily harmonics only on incomplete cycles.

## Measured

Primary is the measured-input travel correction with unchanged calendar and seven-day median daily pattern. Require lower daily, hourly and sixth-warmest-hour root mean square error than the earlier bounded forecast and holding the previous day across all leads and day 14 in both 2024 and 2026. No additional missed or false six-hour warnings in either year. No added 0.05°C error against the bounded forecast under either clock stress or seven disjoint windows. Require at least 80% travel support. A passing historical check would justify another independent test only.

## Results

For 2024, overall daily, hourly and sixth-warmest-hour errors fell from 0.928, 0.998 and 0.973°C to 0.897, 0.933 and 0.936°C. At day 14 they fell from 0.833, 0.910 and 0.895°C to 0.819, 0.877 and 0.858°C.

For 2026, the same comparison gave 1.207, 1.454 and 1.421°C versus 1.196, 1.403 and 1.406°C. At day 14 the values fell from 1.464, 1.708 and 1.776°C to 1.461, 1.674 and 1.728°C. Correcting only incomplete hourly patterns gave 1.459 or 1.464°C overall hourly error.

## Physics

Water already in transit can change the daily mean. Repeating a typical hourly cycle can reduce the effect of an unusual last day without changing the mean.

## Prediction

All point-error comparisons passed, including holding yesterday. The separate tests of warnings and uncertainty failed.

## Decision

Keep these combined temperature estimates for independent checks.

## Limitations

Combine previously reported candidates on 96 autumn launches per summer, without fitting their weights. All observations have already been used. This is an integration test on overlapping historical starts, including reverse-time checks with an effective volume inferred in 2024. The intervals use 2023 errors of that later method. No new reserve or 2025 observations, external downloads or changes to public results.

The temperature screen describes one point in the river. The comparison has no dated competitor for water temperature. A timing estimate and previous choices used the same seasons, so these results require independent checks.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to rerun the joint forecast with the original measurements, weather and prior decisions.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-combine-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-joint-combine-20261229.json)
