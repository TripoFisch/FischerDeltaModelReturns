# Does the storage benefit survive the surveyed channel resistance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ryer-sections-20261231.html) · Forecast scoring · 2026-12-31 · completed

Surveyed cross sections strengthen the Shag and Ryer flow improvements. The same changes worsen Steamboat timing and discharge, leaving a regional obstacle.

## Question

Do distributed profiles and one equivalent section retain the same gains against measured flow and the archived comparison models?

## Method

Simulate distributed and friction-equivalent channel profiles and a mesh-only control on the six open starts. Keep earlier one-third marsh storage, openings and operations unchanged. Run each geometry alone, with Liberty storage divided, with two additional restored marshes and with the mapped Prospect connection.

Separate physical representation from numerical resolution, check all water budgets before using observations, drop one date at a time for sensitivity and reconstruct every third surveyed section independently from its neighbors.

## Measured

Mean-tide and off-design area and resistance, spatial omission error, network water budgets and flow directions. Matched discharge and mean-removed stage error, raw bias, timing and amplitude, opposite signs and high-water errors.

## Results

All 72 new trajectories passed water checks. Both surveyed options passed mean-tide geometry limits, but missed individual omitted cross sections by 43 to 49 m² on average.

With mapped Prospect and all wetlands, the later flow errors at Shag fell from 94.95 m³/s originally to 31.28 and 31.05. Same-source DSM2 also scored 94.95. Ryer improved from 567.51 to 207.45 and 209.17 against DSM2’s 567.81. Both Shag locations and Ryer retained flow gains against the matching split control under every eligible single-date omission.

Steamboat flow error rose from 41.55 to 44.37 and 44.31 m³/s. Its timing error grew from 38 to 45 minutes. Five of ten flow sites deteriorated despite better stage at all ten. Activating the connection on the earlier starts increased Miner error more than fourfold.

## Physics

Similar flow and timing gains across two resistance treatments, but little improvement with mesh refinement alone, support the effect of physical geometry. The dependence on unverified storage and operating dates remains unresolved.

## Prediction

Every new option fails at least one geographic screen. Flow and timing remain vulnerable at Steamboat. Good region-wide level behavior does not ensure good branch discharge.

## Decision

Reject general adoption. Retain both cross-section treatments as private controls for the already registered terrain-based storage trial.

## Limitations

The development starts were previously seen. Archive timing is not certified as a real forecast issue. The final period is shorter and Steamboat and Delta Cross Channel have restricted coverage.

Terrain grid resolution, uncertain vegetation and contact resistance, competing Shag meter positions and the inherited storage split limit interpretation. The separate trial opening Prospect before verified operation deliberately tests a failure mode.

## Reproduction

Follow the geometry, trajectory and high-stage sequence in the README. Use verify_sections.py and verify_high_stage.py on the aggregate tables.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject general adoption. Retain both cross-section treatments as private controls for the already registered terrain-based storage trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ryer-sections-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ryer-sections-20261231.json)
