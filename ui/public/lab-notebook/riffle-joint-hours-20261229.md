# Do sustained heat warnings improve after integration?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-hours-20261229.html) · Joint intake and daily exposure trial · 2026-12-29 · completed

More warm events were detected at the cost of extra false warnings.

## Question

If the temperature error decreases, do fewer warm events go undetected?

## Method

Count warm days with six or more hours over 17.5°C, continuous six-hour runs, distinct verification dates, missed positive opportunities and false warnings. Compare week-long exposure hours separately and repeat at ±0.3°C.

## Measured

Primary is the measured-input travel correction with unchanged calendar and seven-day median daily pattern. Require lower daily, hourly and sixth-warmest-hour root mean square error than the earlier bounded forecast and holding the previous day across all leads and day 14 in both 2024 and 2026. No additional missed or false six-hour warnings in either year. No added 0.05°C error against the bounded forecast under either clock stress or seven disjoint windows. Require at least 80% travel support. A passing historical check would justify another independent test only.

## Results

Across 119 positive opportunities on ten measured 2024 dates, misses fell from 89 to 88 and false warnings increased from 37 to 43. Across 233 positive opportunities on 21 dates in 2026, misses fell from 124 to 106 and false calls rose from 125 to 157. Continuous six-hour events in 2026 gave 126 versus 106 misses and 121 versus 152 false calls.

Mean absolute warm-hour error in week two increased from 5.1 to 5.2 hours in 2024 and 8.7 to 10.0 hours in 2026. Under ±0.3°C target shifts the latter year had 184 to 314 positive opportunities, with additional false warnings in both cases.

## Physics

Retaining a typical afternoon peak increases the number of opportunities to pass the six-hour threshold.

## Prediction

Neither summer met the no-additional-false-warning criterion.

## Decision

Leave the existing warning method unchanged.

## Limitations

Combine previously reported candidates on 96 autumn launches per summer, without fitting their weights. All observations have already been used. This is an integration test on overlapping historical starts, including reverse-time checks with an effective volume inferred in 2024. The intervals use 2023 errors of that later method. No new reserve or 2025 observations, external downloads or changes to public results.

The temperature screen describes one point in the river. The comparison has no dated competitor for water temperature. A timing estimate and previous choices used the same seasons, so these results require independent checks.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to rerun the joint forecast with the original measurements, weather and prior decisions.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-hours-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-joint-hours-20261229.json)
