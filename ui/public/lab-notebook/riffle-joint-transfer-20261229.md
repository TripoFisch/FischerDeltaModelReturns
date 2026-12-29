# Is the result robust to observation gaps and selected dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-transfer-20261229.html) · Joint intake and daily exposure trial · 2026-12-29 · completed

The hourly advantage persisted with different launch clocks and on disjoint starts.

## Question

Do complete unflagged hours, seven disjoint windows and alternate clocks preserve the joint result?

## Method

Reassess on original unflagged complete verification days, the final-hour embargo, the alternative civil clock and seven separate starts. Compare the nominal and equal-observed-date summaries. Check the interval spanning September 1 separately.

## Measured

Primary is the measured-input travel correction with unchanged calendar and seven-day median daily pattern. Require lower daily, hourly and sixth-warmest-hour root mean square error than the earlier bounded forecast and holding the previous day across all leads and day 14 in both 2024 and 2026. No additional missed or false six-hour warnings in either year. No added 0.05°C error against the bounded forecast under either clock stress or seven disjoint windows. Require at least 80% travel support. A passing historical check would justify another independent test only.

## Results

For the seven disjoint launches hourly errors fell from 1.258 to 0.961°C in 2024 and 1.891 to 1.865°C in 2026. Weighting every observed date equally on the full sample gave 0.979 versus 0.911°C and 1.389 versus 1.341°C. Travel history supported 91 of 96 launches each year.

With the final hour missing, hourly errors fell from 1.172 to 0.930°C and from 1.514 to 1.395°C. Under civil labels they fell from 1.170 to 0.936°C and from 1.515 to 1.402°C. Outside September 1 crossings the 2026 hourly error declined from 1.351 to 1.313°C but false calls rose from 97 to 130.

## Physics

The effect extends beyond the scheduled cooling date. The last-hour embargo suppresses yesterday's observed cycle, making the typical pattern more useful.

## Prediction

Both clock tests and the spaced trials passed the point-error limit. Complete unflagged days retained the hourly advantage.

## Decision

Test a separate group of warm dates before using the combination.

## Limitations

Combine previously reported candidates on 96 autumn launches per summer, without fitting their weights. All observations have already been used. This is an integration test on overlapping historical starts, including reverse-time checks with an effective volume inferred in 2024. The intervals use 2023 errors of that later method. No new reserve or 2025 observations, external downloads or changes to public results.

The temperature screen describes one point in the river. The comparison has no dated competitor for water temperature. A timing estimate and previous choices used the same seasons, so these results require independent checks.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to rerun the joint forecast with the original measurements, weather and prior decisions.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-joint-transfer-20261229.json)
