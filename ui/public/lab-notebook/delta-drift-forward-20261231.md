# Will the persistent salt signal survive a new measurement window?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-forward-20261231.html) · Forecast verification · 2026-12-31 · running

We saved the new salt estimate alongside the earlier prediction before the first eligible observation. Both use the same Sturgeon run. The comparison is waiting for measurements.

## Question

Does the rule that won at all 23 historical conductivity gauges also beat both published forecasts and the earlier station estimates after noon?

## Method

This supplement is registered separately from delta-tide-outlook-20261231. The new method was chosen after seeing retrospective results from the earlier months and December through 00 UTC. The two prospective methods share the same issue, targets and weather and cannot count as independent launches. The first partial day cannot be described as a full 14-day forecast.

Require the same unaltered, locked issue ledger and the original prospective file with SHA-256 eee759570d1a7a86b6bd7e863f5c9a0adc68c680ba10478712fa6e91a280da96. Rebuild all nine previously sealed controls with the same locations and earlier station histories. Reproduce every eligible value exactly before adding an alternative. Use the geometry of the published Sturgeon forecast for that same issue. The new estimate must use only that archive and the previously defined drift and drift-context formulas. Retain every recorded clock and restrict both target and observation strictly to after December 31 at 12 UTC. Complete the extra lock before that cutoff or declare it unavailable.

Test only the lasting rule as a new primary conductivity candidate, using the changing-tide estimate without trend restoration at unsupported locations. Also freeze the earlier joint method as the direct control. Preserve the earlier salinity rule without change and use those stations as a numerical identity check. Do not evaluate salinity as a gain for a treatment that does not apply there. Do not update the earlier lock. Keep the numerical input and output private and preserve their hashes.

Use the earlier matching rule, population limits, per-day coverage, measurement tolerances and time boundaries. Assess the combined days 2–14 and day 14 separately. Require the lasting estimate to reduce both median gauge RMSE and pooled absolute error against published Sturgeon, DSM2, holding and the earlier combined method, with a majority of station wins against DSM2 and no station over 10% worse than the issued Sturgeon values. For both main panels and the exact-times panel require median error no greater than the joint method, and on exact times require no increase also against the earlier combined estimate. Require all supported conductivity stations to have a measurement on each complete day and exact-time evidence for all on at least one complete day. Retain the original incomplete first day and all coverage gaps. Require a later complete UTC half-day cutoff after the full issue has elapsed. A success only justifies more independent forecast starts.

## Measured

Reproduction of the original 25 station trajectories

Additional forecasts and effective differences on future conductivity targets

Per-day and complete-period verification on later readings

## Results

Locked 2,225 targets at 25 stations at 10:51:16 UTC, before the noon cutoff. All earlier control forecasts and times were reproduced exactly.

Keeping only lasting changes in the simulated salt trend altered 323 values relative to the first trend rule. It changed 523 relative to the tide adjustment alone at 12 of 23 conductivity sites. Neither marsh salinity estimate changed.

Two synthetic checks passed, including refusal to lock late and refusal to qualify incomplete coverage. The private supplement has SHA-256 ed8a1e332feff9d451514ae600998064edea1b4c33b188d717a4311201f8c1bc.

## Physics

A tide can carry salt into a channel and back again. Retaining a slow shift only where the simulated movement persists and connected gauges agree may separate this exchange from a change in salt supply.

## Prediction

The lasting change should lower both typical station error and average absolute error on days 2–14 and on day 14 itself, without a large loss at any one gauge.

## Decision

Keep both files fixed and wait for the full window. Do not change the issued Sturgeon forecasts or scorecard. A single launch cannot establish a general improvement.

## Limitations

The prior method and the new supplement use the same 04:45 UTC issue. Both were prepared after publication, before the eligible measurements.

The experiment evaluates gauge forecasts. It does not alter simulated salt mass and cannot resolve the origin of a channel-flow error.

## Reproduction

Check the receipt against the private December 31 issue and the original prediction file. Run the two synthetic tests first.

Run score_lasting.py with a complete observation archive after January 14 at 12 UTC. Commands and import directories are in README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep both files fixed and wait for the full window. Do not change the issued Sturgeon forecasts or scorecard. A single launch cannot establish a general improvement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-forward-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-drift-forward-20261231.json)
