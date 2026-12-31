# Can a separate tidal compartment improve flow at both sloughs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/holland-network-20261231.html) · Forecast scoring · 2026-12-31 · completed

Keeping Little Holland water in the northern compartment improved Shag and Ryer against a travel-time partition. Giving the tract its own two openings recovered a southern flow preference but lost those station gains.

## Question

How much of the change comes from reallocating the same storage and how much depends on which of Little Holland’s two physical paths carries the water?

## Method

Use the independently mapped tract and opening sections. Preserve the original combined storage table at every elevation. Keep the northern allocation together, then separate the same area into a pool served from the north, the south or both. Hold the other connections fixed.

Repeat each option with distributed and equivalent channel geometry, both configurations of the restored wetlands and all six earlier development starts. Seal the 96 water trajectories and verify bidirectional exchange, pressure signs, conservation, geometry, clock and unchanged controls before comparing to stations.

## Measured

Root mean square flow and mean-removed level errors, twice-daily phase and amplitude, sign and high-water errors, omitted dates and gross bidirectional exchange shares under a conserved overall storage curve.

## Results

All 96 attempts passed the numerical screens. In the two-opening case the southern entrance carried 90.1–91.8% of gross modeled exchange across periods and configurations. This matches the direction of the independent field description. It does not validate exchange magnitude.

In the later distributed linked case, keeping the extra area in the northern compartment lowered Shag error from 51.48 to 43.32 m³/s and Ryer from 219.86 to 216.81 against the depth-based allocation. The two stations improved on all 28 relevant repeated omission checks in the distributed configurations. None beat the earlier one-third allocation, and high-water errors rose by 0.36 m³/s at Miner and 0.32 at Sutter.

Giving the tract only a northern route, only a southern route or both raised Shag error to 52.17, 55.07 and 55.70 m³/s. Ryer rose to 222.69, 238.62 and 238.93. With both openings, Shag’s timing error rose from 3.22 to 10.33 minutes and Ryer’s from 4.68 to 5.95.

The two-opening configuration reduced Sutter error from 28.47 to 27.91 m³/s and Steamboat from 44.24 to 43.97. Miner rose from 29.31 to 30.84. Against original Sturgeon the linked version improved six of ten later flow gauges and all ten mean-removed level gauges. Earlier Miner error still rose from 24.55 to 109.15 m³/s.

## Physics

Splitting a fixed combined volume into multiple routes can move the tidal phase without adding water. The southern preference is a plausible local feature. Neither the route nor its physical dimensions establish which part of the historical Liberty allocation belongs to this tract.

## Prediction

No configuration retained gains across the older control, local current, stage, high-water checks and sites farther away. The earlier activation problem affects both geographically plausible and simplified candidate geometries.

## Decision

Reject all four changes for operating forecasts. Keep the measured opening asymmetry as independent evidence. Seek observed two-way exchange and time-specific channel partitions before representing the historic storage as separate compartments.

## Limitations

The openings use estimated effective areas derived from historical geometry. Gross exchange includes many cycles of the same water and overlapping replays. It is not the total amount of new water delivered.

The time windows, gauge support and station positions are shared with earlier studies. The unverified Prospect dates preclude prospective claims. A better protected site cannot offset an adverse response elsewhere.

## Reproduction

Run tract_run.py geometry GEOMETRY_ZIP SECTIONS_JSON. Use tract_run.py with the same source base and reference, geometry archive, new output, each route and section variant, and each registered DAY:MODE pair.

Run grade_tract.py PRIVATE LAB216 REFERENCE SPUR_SCORE TERRAIN_RUNS LIBERTY_RUNS RUNS NEW_SCORE. Keep the aggregate tables, then run verify_network.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all four changes for operating forecasts. Keep the measured opening asymmetry as independent evidence. Seek observed two-way exchange and time-specific channel partitions before representing the historic storage as separate compartments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/holland-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/holland-network-20261231.json)
