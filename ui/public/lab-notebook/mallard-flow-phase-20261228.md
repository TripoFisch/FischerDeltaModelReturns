# When does salt change relative to the reported flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-flow-phase-20261228.html) · Delta salinity · 2026-12-28 · completed

Mean salinity rose during positive reported flow and fell during negative flow. Too few individual hours agreed with that pattern to establish direction.

## Question

Does First Mallard salt rise on the same reported flow sign at both nearby stations?

## Method

Take exactly consecutive hourly samples at the first branch on the common provisional USGS conductance, discharge and unflagged reserve salinity clock. Form signed concentration changes and the mean of endpoint reported flows. Separate positive and negative intervals with consistent signs at both ends, excluding slack crossings. Compare conditional changes, sign agreement and the 12.4206-hour phase offset relative to the tide of modeled channel 489 flow in the previously scored November 19 issue. Repeat the conditional statistics for the first and second week separately.

## Measured

Report missing, crossing and near-zero change counts. Require 24 intervals in each sign in both weeks, and at least two thirds in a common change direction with opposite behavior on the other sign in both sensors. Never choose direction or change salts based on this association. No independent metadata or water balance means no orientation decision.

## Results

Mean salinity rose during positive reported flow and fell during negative flow. Too few individual hours agreed with that pattern to establish direction.

Across 313 paired hours the reported discharge peak led model flow by 5.73 hours. During the first week conductivity rose and fell equally often on sustained positive flows.

## Physics

The salt change at one gauge cannot establish the instrument's orientation.

## Prediction

The registered direction test failed.

## Decision

Leave both the observation convention and solver flow unchanged.

## Limitations

The USGS readings are provisional and lack confirmed historical delivery times. Shared instrumentation or processing is possible. Only one sufficiently long month overlaps USGS and the reserve.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Leave both the observation convention and solver flow unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-flow-phase-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-flow-phase-20261228.json)
