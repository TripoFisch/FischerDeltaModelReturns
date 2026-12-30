# Why do independent water tracers sometimes miss 100%?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tag-closure-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Transporting each dye separately caused the discrepancy. A single uniform tracer stayed within 0.000025 percentage points of its target. Combining four independent tracers missed by as much as 1.28 points.

## Question

Is the partition mismatch a loss of water or the result of transporting each label independently?

## Method

Compare the same water and labels on three transport schemes with a single uniform tracer as a separate reference.

## Measured

Four independent mass balances and a unit tracer, maximum departures by time, channel and station.

## Results

In 1,344 quarter-hour frames over all 553 channels on the September 18 replay, the default scheme reproduced each original label and its ledger exactly. Two channels exceeded the one-point limit at some time. At least one did so on 203 frames. The largest discrepancy was a shortfall of 1.277 percentage points in channel 169. At the six monitored channels it reached 0.021 points.

Using the limiter only inside channels reduced the maximum difference to 0.816 percentage points. Every sampled frame then met the one-point limit. Applying first-order upwind everywhere reduced the four-label sum minus the single uniform tracer to below two parts in a hundred trillion.

The first-order method changed at least one gauge fraction by 5.22 percentage points relative to the default. Restricting the limiter to channel interiors changed one by 0.72 points. All 15 independent global mass budgets closed within 1.8 parts per billion.

## Physics

A slope limiter uses the gradients of the scalar being transported. Different labels can therefore receive different corrections even under the same flows. A common constant tracer kept its concentration, while summing independently limited tracers did not reproduce that result.

## Prediction

Additivity alone cannot tell us which scheme gives the most realistic arrival or residence time. No field observations of these numerical dyes exist.

## Decision

Keep the production transport unchanged. Test a shared conservative limiter for multiple water labels before using them as exact mixing proportions. Do not normalize them after transport.

## Limitations

One water history, selected after seeing the partition error. Individual tracer and summed results are numerical checks, not evidence of a measured water deficit.

First-order upwind can broaden a front. Its additive behavior is a control rather than a reason to adopt its travel times.

## Reproduction

Run the September 18 tracer case, then closure.py with its original private cache and results. Verify all four default gauge arrays and mass ledgers before computing the differences. See the README for command order.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the production transport unchanged. Test a shared conservative limiter for multiple water labels before using them as exact mixing proportions. Do not normalize them after transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tag-closure-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tag-closure-20261230.json)
