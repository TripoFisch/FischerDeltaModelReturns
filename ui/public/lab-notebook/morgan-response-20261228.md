# Does thermal memory follow the preceding river conditions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/morgan-response-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Learning thermal memory reduced continuous error but increased first-week category mistakes.

## Question

Does estimating persistence help more than changing the initial anomaly?

## Method

Keep the 72-hour amplitude. Fit a zero-intercept AR(1) to adjacent daily seasonal anomalies over the preceding 60 days at each issue and both reporting delays. Require 20 samples in a day and 20 consecutive pairs somewhere. Bound decay time at one to thirty days. Fall back to fourteen days on weak support.

## Measured

Require no worse errors overall or in either week and no category losses at either delay with an actual gain. Count cases with over 5% loss, inspect seasons, lead and holding.

## Results

At two hours the full RMSE fell from 0.9943 to 0.9711 degrees Celsius. At six hours it fell from 1.0025 to 0.9797.

Two starts at each delay required the existing fallback. The first-week category count failed at both delays.

## Physics

Effective memory can vary with the recent environment. It is not a measurement of residence time.

## Prediction

An aggregate gain did not protect the categories.

## Decision

Keep the fixed decay. Do not carry this estimate into Delta salt.

## Limitations

Same Morgan City 25 starts and as-of requirements as morgan-transfer. Effective thermal memory is not a measurement of travel time.

Historical daily anomalies can have gaps and revisions.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep the fixed decay. Do not carry this estimate into Delta salt.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/morgan-response-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/morgan-response-20261228.json)
