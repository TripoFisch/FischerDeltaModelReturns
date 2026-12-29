# Can a better balance of kinetic head and surface height improve the slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-kinetic-pressure-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Balancing head in 309 increased QUAL wins while worsening net water delivery.

## Question

Does momentum in strongly varying cross sections distort the salt pathway?

## Method

If synthetic tests pass, use the new balance on channels 309 and 310 together, then each separately in the full solver with the one-way repair. Disable it everywhere first. Compare to the identical disabled control and the guarded restart. Use unchanged physical friction, length and conservation in continuity. Retain full constituent ledgers.

## Measured

Apply threemile-water-mass checks. Reject different disabled results, changed control settings, or direction violations. Do not extend this smooth-flow formulation to discontinuities. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The upstream-only variant won 16 of 21 QUAL comparisons and lowered matched RMSE by 1.52 µS/cm, but discharge RMSE rose from 220.30 to 220.54 m³/s.

Changing both reaches lowered matched error 0.72 µS/cm and worsened every signed-volume error. Changing 310 alone helped all six net volumes and raised matched error 0.83 µS/cm.

## Physics

The same momentum approximation drives opposite residual currents on the two reaches.

## Prediction

No solution passed the hydraulic and salt criteria together.

## Decision

Reject both local substitutions and the two-reach variant.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both local substitutions and the two-reach variant.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-kinetic-pressure-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-kinetic-pressure-20261228.json)
