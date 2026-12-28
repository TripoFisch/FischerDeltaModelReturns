# Is the main error the salt level or its changes within each forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-baseline-share-20261228.html) · Delta salinity · 2026-12-28 · completed

Ten of 31 records had most of their squared error in the average offset within each forecast across all four groups, both clocks and both weighting schemes.

## Question

How much of the squared error over each issued trajectory is its mean offset, and how much remains after removing a constant?

## Method

For each station within an issue and lead band decompose the total squared error into the squared mean error times count and the centered residual sum of squares. Combine only within a station and group. Report the mathematical lower bound on RMS after any constant offset per trajectory and compare with holding where available. Recompute with one vote per distinct measured timestamp. Include uncertainty for repeated readings by counting distinct times.

## Measured

Require direct numerical closure to relative 1e-10, and at least 24 pairs in two or more issues. Require a majority of squared error due to the offset on both weighting schemes in each main group for a persistent offset classification. This is an optimistic retrospective bound and cannot be used for prediction or to correct history.

## Results

Ten of 31 records had most of their squared error in the average offset within each forecast across all four groups, both clocks and both weighting schemes.

In the primary group 21 records passed the majority criterion. At Highway 4 and Bacon Island even removing the exact offset retrospectively leaves RMS of 29.13 and 31.91 µS/cm. Holding scored 15.06 and 19.57.

## Physics

The squared-error balance closed to relative 1e-10. A persistent offset can result from starting water or continuing fluxes.

## Prediction

This is a lower bound from future observations. It is unavailable at forecast time.

## Decision

Do not subtract a fitted error. Examine how the flow replaces the starting water and how salt changes on later tides.

## Limitations

These are December development replays through hour 119. The issues overlap. This does not establish performance on new forecasts or day 14.

The final short group does not support an inference. Different instruments can observe related water. Every comparison uses the same eligible targets for both models.

Sharing one vote per reading addresses repeats. It does not make overlapping forecasts independent.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Do not subtract a fitted error. Examine how the flow replaces the starting water and how salt changes on later tides.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-baseline-share-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-baseline-share-20261228.json)
