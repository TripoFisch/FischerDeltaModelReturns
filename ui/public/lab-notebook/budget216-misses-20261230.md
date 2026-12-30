# Which missed zeros actually occurred near slack flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-misses-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

None of the three missed controlled zeros coincided with a measured crossing. The guess that all three were near slack water failed.

## Question

Do the controlled zeros missed by the relative warning coincide with a real zero crossing or with any warning from the uncomplicated natural record?

## Method

Replay all original schedules and warning counts. Before looking at later outcomes, record the prior and present strengths of the observed flow for each missed large zero, using only previous available values for the screening scale.

Separately inspect unaltered readings over two hours either side of each miss to count true observed sign changes and similar levels. Compare every natural alert to the next update and hour of measured flow.

## Measured

Record support and detection, proximity to zero, missed transitions and error against ordinary hold including all natural readings.

## Results

All three controlled misses were at Freeport. Each had 16 uninterrupted quarter-hour pairs around the event, with no observed sign change or zero.

Only one ordinary warning of 58 returned close to the previous flow at the next update. Twelve stayed near the changed reading.

Under uniform 15-minute latency, replacing every flagged measurement by its predecessor raised one-hour RMSE from 70.79 to 71.46 m³/s.

## Physics

Two misses occurred at substantial observed flow, 127.43 and 131.11 m³/s in magnitude. Only one had both endpoints small relative to the prior flow.

## Prediction

Of 58 ordinary relative warnings with uniform 15-minute latency, simple prior substitution improved seven one-hour estimates and worsened 51. It also worsened both surviving-clock estimates.

## Decision

Withdraw the near-slack explanation. Preserve the original flow and quantify the cost of a shorter-lead revision after a new report.

## Limitations

Later changes are descriptive only and cannot support the decision available at an earlier measurement. A crossing at a gauge is not an observation of velocity through the full cross-section.

The subsequent measurements used to check the interpretation were never part of the warning decision.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:51 UTC.
- 2026-12-30 · Closed at 18:52 UTC. Withdraw the near-slack explanation. Preserve the original flow and quantify the cost of a shorter-lead revision after a new report.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-misses-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-misses-20261230.json)
