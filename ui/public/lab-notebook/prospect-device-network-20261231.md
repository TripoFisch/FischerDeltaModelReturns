# Can the full river solver safely close a shallow overflow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-device-network-20261231.html) · Forecast scoring · 2026-12-31 · completed

A local convergence test fixed the numerical overflow failure. Resolving it in the entire tidal network reveals a tradeoff between Sutter and Miner that rules out this geometry.

## Question

Does the locally balanced discharge correction survive a coupled river and marsh calculation without changing the unmodified controls?

## Method

Rebuild the unmodified private snapshot and a separate trial extension. Confirm exact agreement on 18 control replays, water receipts and both sides of the old opening before comparing the six previously open windows.

Keep the physical equation and global tolerance. Compare three ways to solve the device during each coupled step. Require the original budgets, new local residual limit and all original station checks. Preserve the shorter final run.

## Measured

Local head and discharge residuals, sign, water conservation, maximum between-method discrepancies and processor times. Matched station error, timing, strong-current sign and errors during high water against observations and same-source DSM2.

## Results

The old method failed numerical checks on four of six dates. All three alternatives passed every local check on every start, including a November 2 case with flow in both directions and 59 submerged five-minute intervals.

At high water, Sutter flow error fell from 47.21 to 44.52 m³/s across 345 pairs relative to the mapped wetland without overflow. Miner rose from 56.91 to 61.32 m³/s across 340 pairs.

The original, DSM2, mapped and guarded errors at Sutter were 48.02, 47.98, 34.65 and 34.31 m³/s in the later windows. All ten station levels improved from the original. Flow errors rose at five stations. Miner in the two earlier windows deteriorated from 24.55 to 126.22 m³/s with either wetland treatment.

## Physics

Requiring the actual rate as well as the head relation prevents a small squared residual from accepting flow with the wrong sign near a dry lip. That resolves the earlier numerical rejection without changing surveyed dimensions or forcing.

## Prediction

All three approaches fail the same Miner, Steamboat and Shag tests. The major Sutter gain comes from the connection, with a much smaller effect from the crest.

## Decision

Reject hydraulic adoption. Retain the isolated convergence checks for numerical development and require dated operations before another geometry trial.

## Limitations

These are previously inspected development replays sharing an archival hydraulic source. Its inputs have not been certified as available in real time. No sealed period was opened.

Different subdivisions lead to instantaneous differences up to 5.36 m³/s along the network even with tight device tolerances. Sparse coverage at Steamboat and Delta Cross Channel limits transfer. The earlier periods deliberately test a potentially false opening date.

## Reproduction

Run the three private no-change groups, three interventions and grade command in the accompanying README. Recheck the recorded receipts, numerical balance and high-water decisions with verify_coupled.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject hydraulic adoption. Retain the isolated convergence checks for numerical development and require dated operations before another geometry trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-device-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-device-network-20261231.json)
