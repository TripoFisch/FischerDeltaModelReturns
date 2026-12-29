# Does daily heating obscure a river temperature change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/morgan-front-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Removing the last three days of predictable cycling improved Morgan City temperature estimates.

## Question

Is a trend hidden within the last three days?

## Method

Remove a linear trend and 24-hour and lunar semidiurnal components from the eligible last 72 hours of seasonal residuals. Use only the fitted level at the latest available sample, clipped to past extremes. Leave the 14-day decay unchanged. Fall back on weak support.

## Measured

Use morgan-response criteria for both delays, against the same control and holding.

## Results

On 25 starts the two-hour full RMSE fell from 0.9943 to 0.9480 degrees Celsius. At six hours it fell from 1.0025 to 0.9608. Both weeks and the category checks passed.

Individual starts still lost. Eleven and twelve full-period errors respectively were over 5% worse.

## Physics

A fitted level can follow a front without projecting the slope forward.

## Prediction

The pooled result passed the transfer screen.

## Decision

Use the estimator as a hypothesis in the Delta. Leave Morgan City production alone.

## Limitations

No future trend extrapolation. A daily residual is not a direct measurement of mixing.

The 25 starts overlap and a thermal anomaly has different physics from conductivity.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Use the estimator as a hypothesis in the Delta. Leave Morgan City production alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/morgan-front-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/morgan-front-20261228.json)
