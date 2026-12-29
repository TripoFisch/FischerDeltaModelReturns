# Are combined errors more predictable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-uncertainty-20261229.html) · Joint intake and daily exposure trial · 2026-12-29 · completed

The combined calculation produced intervals that were too narrow in 2026.

## Question

Do 2023 residuals transfer better under the combined method?

## Method

Add 2023 signed lead-specific error samples for daily means and sixth-highest readings to each 2024 and 2026 forecast. Score nominal 80% bands and crossing probabilities on common support disaggregated by day 14.

## Measured

Require 75–85% coverage and lower interval and probability errors than the earlier bounded forecast in both summers at day 14 and all leads. These retrospectively computed errors are unavailable at the time of historical issue.

## Results

The 80% day-14 intervals for daily means covered 85.4% of 2024 observations and 61.5% in 2026. The sixth-highest hourly reading gave 85.1% and 59.3%. Only 54 of 91 complete final days were inside the 2026 hourly threshold interval.

For the sixth-highest hourly reading, day-14 probability errors fell from 0.0216 to 0.0190 and from 0.1173 to 0.1088. Daily-mean threshold errors rose from 0.0191 to 0.0229 and from 0.0270 to 0.0290.

## Physics

The previous residual distribution did not represent the later warm conditions adequately.

## Prediction

Both the coverage and daily-mean probability requirements failed.

## Decision

Do not publish these bands as calibrated uncertainty.

## Limitations

Combine previously reported candidates on 96 autumn launches per summer, without fitting their weights. All observations have already been used. This is an integration test on overlapping historical starts, including reverse-time checks with an effective volume inferred in 2024. The intervals use 2023 errors of that later method. No new reserve or 2025 observations, external downloads or changes to public results.

The temperature screen describes one point in the river. The comparison has no dated competitor for water temperature. A timing estimate and previous choices used the same seasons, so these results require independent checks.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md to rerun the joint forecast with the original measurements, weather and prior decisions.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-joint-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-joint-uncertainty-20261229.json)
