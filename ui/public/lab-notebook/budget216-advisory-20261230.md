# Can a bounded live-style stream reproduce the warning without knowing the future?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-advisory-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

A small streaming implementation reproduced the earlier numerical review decisions without access to later reports.

## Question

Does a small station-blind implementation give the same decisions as the earlier offline warning when it receives only one batch at a time?

## Method

Feed the same seven open station windows and admitted bypass data one effective receipt batch at a time. Use the same two information clocks. No storage, retrieval or raw revisions outside this isolated experiment.

Independently recompute the warning using only ordinary Python, at most 104 hours of quarter-hour memory per station and no site identifiers. Compare every advance, warning, history state and controlled intervention directly with the archived study.

## Measured

Require identical natural warnings, supported decisions, coherent flag and all four disturbance decisions. Check late arrivals, signed values, constant flows, deletion-free abstention and future leakage.

## Results

There were 38 ordinary review flags on a uniform 15-minute delay and no numerical warnings on surviving writes. The missing-context state remained separate.

The streaming decisions also agreed for all four controlled perturbations at each update. No original measurements changed.

The surviving replay admitted 593 historical-only batches without issuing a retroactive assessment.

## Physics

One station and at most 416 quarter-hour slots provide the prior comparison. The worker does not identify gauges by name or alter reported values.

## Prediction

All 5,409 surviving-clock decisions and 257,932 simulated-clock decisions agreed exactly with the reference alarms, eligibility and historical phase. This is a software test, not a forecast gain.

## Decision

Keep the standalone advisory offline. Require stronger reversal, first-receipt and field support before operational use.

## Limitations

A stream replay of final writes does not recover missing earlier history. Exact numerical replication would establish implementation equivalence only.

Offline equivalence cannot identify field faults or reconstruct the lost first-write history.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 19:01 UTC.
- 2026-12-30 · Closed at 19:05 UTC. Keep the standalone advisory offline. Require stronger reversal, first-receipt and field support before operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-advisory-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-advisory-20261230.json)
