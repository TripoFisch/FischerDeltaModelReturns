# Does the full daily discrepancy resolve an error beyond instrument and tidal scatter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-freshness-guard-20261228.html) · Delta salinity · 2026-12-28 · completed

A conservative estimate of resolved signal won more nominal comparisons with DSM2.

## Question

Residual energy can be comparable to signal energy at a single gauge. This might be a poor reason to add mass.

## Method

Compare a nonnegative signal power estimate, subtracting the pre-issue discrepancy variance from the squared offset and dividing by its original power, with a spatially varying fractional counterpart. Separately require a resolved signal against the model tidal swing itself, with a gain of signal power divided by signal power plus variance of the prior simulated concentration. Use all 25 hours and the original mean surviving kernel. No gauge-specific settings.

## Measured

Keep only joint nominal passes from delta-marine-fraction. Require a reduction on excluded gauges and keep adverse leads visible.

## Results

Subtracting the scatter from the estimated power reduced mean relative error by 0.286% for the constant increment and 0.283% for the fractional one. Weighting by the model tide reduced the mean by 0.278%.

Each won 16 of 21 full comparisons and 97 against holding on standard inputs. The largest adverse change was 2.53% across these alternatives.

## Physics

The sensitivity to scatter reflects uncertainty about water sampled at different phases.

## Prediction

The matched win count improved on the nominal dates. Those dates have been used many times.

## Decision

Carry the three candidates into the uncertainty screen.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Carry the three candidates into the uncertainty screen.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-freshness-guard-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-freshness-guard-20261228.json)
