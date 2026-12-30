# Can upstream readings corroborate abrupt flow changes as they arrive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-context-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Changes at Vernalis and Gridley lacked coincident upstream support. Extending the check to three-hour swings raised mostly tidal alerts at Freeport.

## Question

Could a downstream gauge warn of an unusual discrepancy using physically reachable upstream observations available at the same instant?

## Method

Use the seven open river intervals and each previously supported route. Exclude overlapping route variants from independent counts. Take the surviving write clock and a separate uniform 15-minute delay.

Test the established abrupt movement trigger and a slower three-hour displacement against all prior visible feeds under three transit speeds.

## Measured

Measure the number of changes explained by upstream flow, unavailable comparisons, first follow-up times and error against subsequent unchanged measurements.

## Results

At a uniform 15-minute delay, two abrupt episodes survived on 131,294 eligible updates. Both had another update after 15 minutes.

Of 56 slower episodes, 54 were at Freeport and only one showed upstream agreement. A previous-day sign reversal accounted for just seven.

For unresolved slower episodes on that clock, replacing the current flow with the earlier one raised one-hour RMSE from 80.79 to 245.65 m³/s.

## Physics

A route with no matching upstream movement may receive other forcing. Unmeasured tide, storage and withdrawals remain possible even where earlier gauges agree.

## Prediction

Substituting a past flow hurt 54 of 55 unresolved three-hour episodes on the uniform-delay clock and all 11 on the surviving-write clock.

## Decision

Retain measurements and raw scores. Test a recurring tide comparison before expanding this alert.

## Limitations

Input sums leave out lateral flows, demand, tidal forcing and storage. Route support can qualify a warning but cannot certify a bad gauge.

Only one receiving station showed agreement. The independent station condition failed. The older write history may be unavailable.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:43 UTC.
- 2026-12-30 · Closed at 18:45 UTC. Retain measurements and raw scores. Test a recurring tide comparison before expanding this alert.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-context-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-context-20261230.json)
