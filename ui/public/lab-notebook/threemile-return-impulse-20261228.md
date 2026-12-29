# Can the slough give back an induced circulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-return-impulse-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Letting the projected current relax did not restore the water budget.

## Question

Some phase errors may come from an overly strong wave even if the residual level is set elsewhere.

## Method

Solve the same one-step cycle pressure from full mapped drag, from the tidal anomaly or from the carried momentum version of tidal drag. Subtract the exponentially relaxed circulation itself. Use one inverse lunar angular frequency. Compute only from past and current values. Log mean transport, work, renewal, and every junction balance before and after. Keep instantaneous channel volumes and boundary flow exact.

## Measured

Apply threemile-oscillatory-head rules. Track whether the corrected currents dissipate work on average and reject active amplification. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The full, tidal and momentum versions reduced median discharge error to 217.06, 217.12 and 194.09 m³/s respectively. Each improved just one net volume.

All did negative work against the projected force, but matched conductivity error increased by 0.21, 0.21 and 1.48 µS/cm.

## Physics

A dissipative response can still deliver an incorrect net volume as the tide changes.

## Prediction

The competitor and water criteria both failed.

## Decision

Reject all three return-current alternatives.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three return-current alternatives.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-return-impulse-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-return-impulse-20261228.json)
