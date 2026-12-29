# Were changing releases preceded by detectable storage pressure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-state-20261229.html) · Scheduled releases · 2026-12-29 · completed

Shasta storage changed from having very little room to being substantially above the recorded seasonal reference during the difficult winter launches.

## Question

Do storage, inflow, prior reservoir drawdown and branch discharge distinguish rapidly rising Keswick releases from steady operations?

## Method

Collect time-labelled historical CDEC reservoir storage and flow for Shasta and Keswick. Cross-check native units, elevation and availability, direct releases where available, quality flags and timing versus the original downstream KWK20 archive. Use the measured future only to diagnose after launch. Fit no operational coefficients to the 22 development episodes.

## Measured

Keep reservoir storage and discharge separate. Compute daily changes on matched support. Check clock sensitivity and alternative reported flow sensors. Treat prior-to-future associations as exploratory diagnostics only.

## Results

On 30 January 2024 the latest storage was about 8,000 acre-feet below the last admissible reference. On 20 February it was about 202,000 acre-feet above it. We kept the two-day observation delay.

Storage minus reference reproduced the reported excess to the acre-foot across earlier matched days. The 2026 mean absolute discrepancy was 0.09 acre-feet. Unallocated daily storage change averaged 4.68 m³/s in absolute value in 2026.

## Physics

The seasonal reference changes substantially, even at an unchanged physical reservoir capacity.

## Prediction

These checks establish consistency of the supplied quantities. They do not predict operations.

## Decision

Carry the time-labelled limit and water ledger forward in experiments. Keep the inlet and outlet meters distinct.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-state-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-state-20261229.json)
