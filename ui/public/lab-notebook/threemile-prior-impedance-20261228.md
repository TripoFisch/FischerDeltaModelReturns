# Can fixed antecedent impedance avoid rectifying a reversed current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-prior-impedance-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Fixing the projection weights from the last tidal day helped some discharge scores without a salt gain.

## Question

Do changes in hydraulic resistance correlate with the tide enough to create spurious net transport in the projection?

## Method

Freeze hydraulic weighting from the mean of the preceding 25 hours of modeled water and velocity at issue. Compare a linearized distributed resistance times the tidal anomaly, a signed quadratic departure, and a mapped change in momentum alone. Fit nothing from measured flow. Hold only weights fixed, use actual dynamic discharge and the original conservative cycle projection.

## Measured

Require no node mass imbalance, negative mixing or net injection of mechanical energy. Apply threemile-oscillatory-head and full paired salinity rules. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Antecedent linear and quadratic weights reduced median discharge error to 210.72 and 212.99 m³/s but improved net volume on only two starts each.

The inertial alternative improved all six net volumes and brought discharge error to 220.14 m³/s. Matched error increased 0.11 µS/cm and whole mean relative error rose 0.030%.

## Physics

A fixed weighting removes one form of tidal covariance while preserving nodal continuity.

## Prediction

None improved overall water and salinity together.

## Decision

Reject these alternatives.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these alternatives.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-prior-impedance-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-prior-impedance-20261228.json)
