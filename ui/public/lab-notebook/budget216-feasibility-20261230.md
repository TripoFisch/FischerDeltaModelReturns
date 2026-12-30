# Was a fixed route blocked by a calibration it never used?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-feasibility-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

A calibration requirement had blocked three feasible fixed-route calculations in the earlier offline trial. Running those paths directly improved all three against measured centers.

## Question

Would evaluating fixed travel directly avoid a false missing-history fallback, and would the newly supported estimates help or hurt against measurements?

## Method

Reproduce the earlier conditional no-provider inlet test exactly at Freeport and Vernalis. Do not change the original archives, algorithms or prior evidence.

Compare a second independent fixed candidate that checks only the actual delivery and closure inputs, without trying to fit travel fractions. Separately retain the original full upstream route and a single nominal-speed control.

## Measured

Compare exact agreement wherever the original fixed calculation ran. Measure recovered support, per-start error and water accounting at all clocks.

## Results

On November 19 the fixed test recovered Freeport estimates at 6, 12 and 24 hours of delay. All 81 previously supported site, lag and date cases agreed with the earlier control.

Over all seven starts at six-hour lag, Freeport full-period RMSE fell from 66.42 under the earlier fixed procedure to 65.03 when assessed independently. Holding scored 67.53.

At Vernalis the nominal direct error remained 11.23 versus 11.33 m³/s holding over 14 days. The nominal full-period guard failed.

## Physics

Delivery along predetermined travel routes needs measured inflow support but no observations for fitting route weights. All 84 direct scenarios had valid transport and retained the required water balance.

## Prediction

At a six-hour reporting lag on November 19, Freeport first-day RMSE fell from 138.79 to 110.51 m³/s and full-period RMSE from 103.07 to 96.75. Vernalis still failed the joint threshold.

## Decision

Separate fixed eligibility from optional fitting in future research. Preserve older results and test additional issue times before using the estimates.

## Limitations

Availability of an estimate does not imply predictive gain. These are diagnostics of an earlier research harness, not a fault in the deployed solver.

This corrects the scope of a research comparison. It does not demonstrate an operating bug or establish gains over an available agency forecast.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 19:03 UTC.
- 2026-12-30 · Closed at 19:06 UTC. Separate fixed eligibility from optional fitting in future research. Preserve older results and test additional issue times before using the estimates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-feasibility-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-feasibility-20261230.json)
