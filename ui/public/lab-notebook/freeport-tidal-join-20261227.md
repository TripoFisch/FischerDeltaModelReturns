# Does a tidal snapshot leak into Freeport’s daily river input?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tidal-join-20261227.html) · River budgets and transport · 2026-12-27 · completed

A held Freeport boundary could retain part of a tide as net flow. Using the last complete 25-hour span cut next-period error from 38.87 to 36.55 m³/s over 687 November cutoffs.

## Question

Can the model create a freshwater pulse at the start of a forecast even when the mean discharge is constant?

## Method

Test the existing 25-hour Freeport input path on a stationary 25-hour tide with a constant mean forecast. Sweep issue phase. Test an unchanged river, a tide with no forecast, a real mean ramp, and an untidally averaged control. Inspect whether the final full mean window is included. Test anchoring the join to a complete observed mean before combining with a mean-flow forecast.

## Measured

Check the mean, phase-dependent false flow, volume over the first two days, end support and known mean changes. Compare across synthetic phases and frozen November Freeport observations, using existing data at each cut only. The November no-forecast comparator is the following observed tidal mean at the same station.

## Results

A held Freeport boundary could retain part of a tide as net flow. Using the last complete 25-hour span cut next-period error from 38.87 to 36.55 m³/s over 687 November cutoffs.

The moving average also dropped its last full window. Both defects reproduced on the original implementation. In the no-provider test the worst artificial change fell from 23.38 m³/s to numerical precision. Raw unaveraged inputs were unchanged.

A separate test with an available flat forecast still showed a phase-dependent artifact of up to 63.60 m³/s for an imposed 100 m³/s tide.

## Physics

A hold should start from the last supported tidal average. Missing future inputs must not truncate that tide.

## Prediction

The fallback now reproduces holding the previous measured tidal mean. The 687 overlapping windows are a historical check, not an independent forecast test.

## Decision

Retain the running-window and no-provider hold repairs locally. Leave the provider transition under investigation.

## Limitations

These records overlap and have been examined before. A causal observation-time replay cannot establish what was available at the original publication time.

No matching historical provider forecast was available. No reduction in downstream fork errors is claimed.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the running-window and no-provider hold repairs locally. Leave the provider transition under investigation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tidal-join-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tidal-join-20261227.json)
