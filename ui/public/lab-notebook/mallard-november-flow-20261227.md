# Does the First Mallard flow discrepancy repeat in the earlier storm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-november-flow-20261227.html) · Delta salinity · 2026-12-27 · completed

Both models disagreed with the discharge sign at 1,151 of 1,328 times. Negating the comparisons reduced that to 177.

## Question

Is the relation between the mapped gauge and channel 489 stable on an earlier independent water simulation?

## Method

Use the same November 19 own hydraulic replay and DSM2 reference as the slough study. Clip to the identical post-origin interval and compare channel 489 ends and their mean with available USGS discharge, diagnostics for both sign conventions. Check node 398 with 488 and 490 flows and lateral inputs and compare how much of the return is supplied by 488.

## Measured

Score exact quarter hours against observations and issue-time persistence within six hours, separately report missing coverage, flow balance and branch volumes. Use volume continuity to check signs.

## Results

Both models disagreed with the discharge sign at 1,151 of 1,328 times. Negating the comparisons reduced that to 177.

Sturgeon’s original RMS error was 17.38 m³/s, DSM2’s 17.37 and holding steady gave 11.22.

## Physics

The model balances water across 398. Channel 488 supplied 55.8 percent of modeled inflow from that fork into 489.

## Prediction

The alternative sign is an interpretation test. It does not establish a forecast improvement.

## Decision

Keep the solver direction. Require an independent gauge direction and location check before any sign correction.

## Limitations

A sign mismatch may involve orientation, different cross sections or timing. No station direction is verified here.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the solver direction. Require an independent gauge direction and location check before any sign correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-november-flow-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-november-flow-20261227.json)
