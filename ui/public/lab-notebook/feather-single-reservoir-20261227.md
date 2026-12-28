# Does using the actual junctions help compared with one storage time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-single-reservoir-20261227.html) · River budgets and transport · 2026-12-27 · completed

One reservoir per tributary was slightly better in warm water but worse in April and November than representing each reach.

## Question

At fixed mean lag, is the topology of the lower Feather needed to account for dispersion?

## Method

Replace the three reservoirs per side stream with one using the sum of the same three times. This preserves the ideal impulse mean, with a broader response and less delay at onset. Keep the identical spinup, sources, masks and anchor.

## Measured

Require a decrease in both RMS and MAE during the first transit relative to the three-reservoir version across all periods. Check for later losses above five percent, mixed seasonal behavior, negative predictions and low support. Do not select an event-specific reservoir count.

## Results

One reservoir per tributary was slightly better in warm water but worse in April and November than representing each reach.

First-transit RMS changed from 13.22 to 16.26 m³/s in April, 4.93 to 4.89 in May through October and 10.32 to 10.37 in November. The corresponding absolute errors changed from 8.42 to 9.91, 3.45 to 3.44 and 7.19 to 7.21.

## Physics

Equal mean travel time does not guarantee equal response near the start of a pulse.

## Prediction

A single storage time failed to generalize.

## Decision

Reject the one-stage substitution.

## Limitations

The longer warmup discards starts after gaps. Overlapping starts and revised measurements cannot verify as-issued skill. Historical Gridley geometry remains an upstream proxy. No matching competitor forecast at Verona.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the one-stage substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-single-reservoir-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-single-reservoir-20261227.json)
