# Can the surviving-water gauge estimate run without the Delta archive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-water-replay-20261228.html) · Delta salinity · 2026-12-28 · completed

The portable point estimator reproduced every simulated reading across the six cases.

## Question

A portable model needs the estimate to depend on measured history and modeled water, not station IDs or development files.

## Method

Implement the passing surviving-water rule as an opt-in point helper using 25 pre-issue hours, increasing model times, upstream flows, volumes, original forecasts and caller-supplied quality control. Keep physical salt untouched. Require receipt times by default. Recreate every eligible and unsupported gauge in the six reference runs with explicit replay mode. Test irregular clocks, insufficient coverage, revisions, reverse flow, changing volume, and the response of water that exited before the tide turned.

## Measured

Keep only if observed inputs and results match the registered traceoldoutside calculation within 1e-8 µS/cm, no excluded forecast changes occur and synthetic budget, timing, positivity and regression tests pass. No fit to an individual station and no change to issued products.

## Results

All 346,064 quarter-hour outputs at 43 locations matched the original calculation. The estimate changed values at 25, 20, 18, 20, 22 and 9 sites respectively. All eight excluded series remained unchanged.

Synthetic tests rejected conflicting and misaligned inputs. Late revisions and future observations could not move a forecast. The historical runs explicitly used measurement time.

## Physics

The routine uses actual water displacement and records how much original water survived each reversal. It returns a separate gauge series without editing the tracer.

## Prediction

Numerical equivalence demonstrates implementation consistency. It cannot establish performance at a new location.

## Decision

Retain the opt-in point method locally. No live deployment.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the opt-in point method locally. No live deployment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-water-replay-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-gauge-water-replay-20261228.json)
