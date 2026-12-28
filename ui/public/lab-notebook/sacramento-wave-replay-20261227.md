# Does correcting the routing clock change the April Sacramento budget?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-wave-replay-20261227.html) · River budgets and transport · 2026-12-27 · completed

The revised clock preserved all five April water budgets and the network ledger. All 180 error comparisons retained the same sample counts.

## Question

Does the portable clock correction preserve observed-boundary water budgets and conditional hydrograph scores across Sacramento River gauges?

## Method

Reproduce the archived April 2026 river budget and component cases on the Proxmox guest, once with the original reach timing and once with the revised timing. Check whether the diagnostic actually uses this kernel. Hold the frozen inputs, plan and 1 km discretization fixed.

## Measured

Check numeric results, arrival errors, maximum score changes, conservation diagnostics and input hashes for all available gauges. Treat unaffected independent components as controls only.

## Results

The revised clock preserved all five April water budgets and the network ledger. All 180 error comparisons retained the same sample counts.

The largest absolute error change was below 0.0002 m³/s across the five gauges, six transit cases, three other predictors, two time windows and two aggregation intervals.

## Physics

The independent water ledgers matched exactly. Travel to Freeport changed by less than a second on the main stem.

## Prediction

The main-stem test shows no material regression. It barely exercises the ungauged tails where the timing correction matters most.

## Decision

Keep the clock correction on the strength of the controlled pulse tests. Retain this replay as a separate check.

## Limitations

This conditional replay uses actual future releases and tributary observations. It does not measure forecast skill.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the clock correction on the strength of the controlled pulse tests. Retain this replay as a separate check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-wave-replay-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-wave-replay-20261227.json)
