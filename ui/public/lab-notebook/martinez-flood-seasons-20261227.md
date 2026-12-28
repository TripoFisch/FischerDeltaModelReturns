# Is less salt entering on flood tides a persistent feature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-flood-seasons-20261227.html) · Delta salinity · 2026-12-27 · completed

Across three historical events incoming water sampled conductivity 1,556 to 1,614 µS/cm lower than the corresponding time means.

## Question

Does the modeled sea inflow also preferentially sample fresher readings in the earlier October and November historical events?

## Method

Use only already reported October 3 and November 2 and November 17 conditional historical events in martinez_filtering, excluding any reserve. Read only declared files with hashes. Align five-minute stage inflow, held concentrate inputs and raw measured MRZ hours. Compute incoming-water and time means of observed conductivity for each complete event with the same recorded clock. Compare source input with observations separately on rising and falling exchange.

## Measured

Report paired count, missing hours, mean conductivity difference, incoming flux, flood and ebb time fractions, and the difference between flood-weighted and time-mean measurements. Include unweighted and weighted results, stage-flow and volume coverage. Require the same direction across available cases for a persistent association. If raw flux or time is unavailable, do not infer it from model error.

## Results

Across three historical events incoming water sampled conductivity 1,556 to 1,614 µS/cm lower than the corresponding time means.

The comparison retained 336, 336 and 335 simultaneous hours. No missing hour was filled.

## Physics

The November 19 relationship was already present on the earlier conditional waters.

## Prediction

Conditions are historical. No independent prediction advantage was tested.

## Decision

Retain the phase comparison for future boundary tests.

## Limitations

Known historical forcing and overlapping November windows limit generalization. One gauge cannot resolve vertical exchange.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the phase comparison for future boundary tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-flood-seasons-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-flood-seasons-20261227.json)
