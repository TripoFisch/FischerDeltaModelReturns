# How much of Rio Vista's error could the incoming river explain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-attribution-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

When the incoming river was warmer or cooler than the model assumed, the resulting heat could account for a measurable share of later Rio Vista errors. We needed measurements taken after issue to test this explanation. It gives no forecast improvement today.

## Question

Do measured Freeport temperature errors have the right timing and magnitude to explain Rio Vista errors?

## Method

For each forecast day compare measured and modelled Freeport temperature on intervals with flow into the Delta. Weight by entering volume. Require 48 measured receiving intervals and coverage of at least 80 percent of the incoming volume. Leave unsupported days unchanged.

Use the previously tested one-day pulse response to estimate the effect at Rio Vista. Do this separately from all forecasts. Compare the original and remaining errors over the full interval, before the first detectable response and from the first peak onward.

## Measured

Use the same Rio Vista measurements and seven starts as the completed forecast comparison. Require lower error on five starts, a lower mean after removing any start and a full-record gain larger than the largest root mean square discrepancy of the active approximation tests at Rio Vista, 0.0282°C.

## Results

Freeport met both receiving-water requirements on 67 of 98 days including partial days. The October 3 start had no qualifying days. The October 18 effect was only 0.00022°C root mean square. Both starts remain in the analysis.

In the solver alone the mean Rio Vista error fell from 0.493 to 0.425°C after accounting for the measured upstream difference. Five starts improved. The combined station estimate went from 0.471 to 0.391°C on six improving starts. One of these improvements was negligible. Removing any start left a gain of more than 0.043 and 0.052°C respectively.

Before the first detectable arrival the combined estimate stayed near 0.222°C. From the first peak onward the remaining error fell from 0.535 to 0.434°C. That timing is consistent with the river carrying part of the original error into Rio Vista.

## Physics

The upstream heat signal reaches the western Delta late enough to explain part of the second-week temperature problem while leaving the early error largely unchanged. A common cause could still affect both stations.

## Prediction

The earlier trial forecast did not predict the required change in incoming water accurately enough. A realistic estimate of upstream heat transport remains necessary.

## Decision

Test upstream temperature observations available before issue, water releases and travel time to Freeport. Keep the measured later inputs out of every forecast.

## Limitations

Later measured inputs are unavailable to the forecaster. These values cannot be scored as a forecast, promoted or used to rank models. Some river temperatures may reflect common weather or gauge bias. The shifted response is approximate and could change with later releases or tides.

The prior forecast errors give an empirical size for approximation errors. They do not bound errors for all possible upstream changes. No independent dates have been used.

## Reproduction

Run review_scores.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered an after-the-fact attribution test and error floor before comparing measured changes downstream.
- 2026-12-30 · The post-event evidence supports upstream heat as one contributor. No new forecast has been made.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-attribution-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-attribution-20261230.json)
