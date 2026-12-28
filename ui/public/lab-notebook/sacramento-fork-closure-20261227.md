# How much of the slough error is already in the water arriving from Freeport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-fork-closure-20261227.html) · River budgets and transport · 2026-12-27 · completed

Freeport has levels but no paired discharge in these files. Attribution to upstream inflow is blocked.

## Question

Is the common branch deficit a deficit at the upstream boundary, partitioning through branches, or water in transit?

## Method

Check the channel map and positional support in the archived Sacramento runs. Verify signs and the reference flows against the amber31 control. Subtract the same lagged Freeport series from the sum of Sutter, Steamboat and the main channel for model and gauges. Separate the upstream component from the change along the reach. Check daily means and matched DSM2 and persistence where supported.

## Measured

Report common sample counts, mean error and RMS in cubic metres per second upstream, downstream and in their difference. Use zero and three hours for the transit sensitivity, and 25-hour complete windows to reduce tidal contamination.

## Results

Freeport has levels but no paired discharge in these files. Attribution to upstream inflow is blocked.

On complete 25-hour spans the combined branch flows averaged 33.93 and 41.29 m³/s low, within 0.02 m³/s of DSM2’s corresponding biases.

## Physics

The shared error could involve forcing or storage. The raw channel export and the archived control do not match exactly.

## Prediction

These are replays. There is no common issue-time hold in the paired trial file.

## Decision

Do not infer an added supply. Require a matched upstream series and verified times.

## Limitations

The second export has 1,638 times for 2,017 flow records. Excluded from attribution. Gaps reduce the number of complete windows.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Do not infer an added supply. Require a matched upstream series and verified times.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-fork-closure-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-fork-closure-20261227.json)
