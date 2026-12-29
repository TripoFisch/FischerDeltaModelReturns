# Can a better boundary condition reach the lower gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-propagation-20261229.html) · Scheduled releases · 2026-12-29 · completed

A lower Keswick error did not guarantee lower error at Colusa and Wilkins Slough.

## Question

A better upstream forecast can become a poorer downstream one. How does replacing the release component change the error at each station?

## Method

Use the earlier 2018–22 fitted winter transfer from Bend to Colusa and Wilkins. Compare feeding it native HEFS Bend, a hold plus the supplied five inflows, seven-day pressure, the fixed development choices and calibrated station flow. Compare against agency predictions at the same gauges. As a separate alternative, propagate only the change in upstream forcing through the fixed path and apply that difference to the direct agency predictions at each downstream station. Guard against incomplete launch history. Repeat the three startup-volume perturbations and restrict to matched support. All supply paths use shared agency information. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Over 873 matched earlier downstream gauge-days, routing the new release with agency tributaries gave 190.2 m³/s RMSE versus 213.9 for the agency ensemble mean. Routing native Bend alone gave 194.7.

On 165 later gauge-days the routed candidate scored 174.4 versus the matched agency 172.2. The matched deterministic comparison was 157.8 versus 150.9. Applying only the routed difference raised the full-horizon error to 188.2.

## Physics

Downstream exchange, storage and lateral inputs affect the result independently of the release boundary.

## Prediction

Neither direct rerouting nor applying the propagated difference beat the agency consistently on the six new launches.

## Decision

Keep the downstream trials separate from the upper-river gain and test causal lateral input and storage.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-propagation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-propagation-20261229.json)
