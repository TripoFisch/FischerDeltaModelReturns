# Do past current swings predict the size of the next tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-gain-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Rescaling the oscillation improved speed at all four New York pairs but lost direction.

## Question

Can a station response that preserves the forecast mean reduce current error without moving the clock?

## Method

New York timing adjustment increased October error at both meters. On the same matched two October and two December samples, estimate a dimensionless response from the ratio of standard deviations of measured and modeled speeds during the two days before issue. This tests how strongly a point responds to the modeled current including other tidal frequencies. Apply it to departures from the modeled target mean, preserving net signed current over exactly the next five days. Require 75% history coverage and a nonzero variance. Compare raw and held readings, one-to-one same-direction reversals and RMSE. This is a point measurement estimate. It does not reset solver flow.

## Measured

Require lower current RMSE in at least three of the four cases, no loss over 5%, better mean absolute error overall, no drop in total sign agreement and no increase in typical reversal timing error. If passed, try these equations on the four Bay discharge series independently. Never transfer a gain value. No second choice after scoring.

## Results

The centered gain reduced all four RMSEs. Directional agreement fell in aggregate.

## Physics

A gain around a nonzero mean moves some zero crossings.

## Prediction

Speed alone is an incomplete current score.

## Decision

Reject centered gain and test a sign-preserving method.

## Limitations

Use current-transfer.json and four series from new-york-transfer-20261228. All development, no held reserve, no operational decision.

These tests reuse the two historical windows.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Reject centered gain and test a sign-preserving method.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-gain-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-gain-20261228.json)
