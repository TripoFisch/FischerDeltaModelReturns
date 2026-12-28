# Do corrected salt units leave tides and river flows unchanged?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-salt-replay-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

The water moved identically. The compact files missed the salt precision limit in two of three regions.

## Question

When two runs see the same water, does the expected salinity scaling survive transport, pooling and publication?

## Method

Repeat three regional solves on the same frozen historical drivers, allowing seven days for initial adjustment and two comparison days. Inspect every quarter hour and read back daily fields.

## Measured

Paired flow, depth, level, area, salt and pool checks with source receipts and file readback.

## Results

The water moved identically. The compact files missed the salt precision limit in two of three regions.

Across 7,104 channel and 960 pool values, the largest difference from the expected factor of 553.54 was below one trillionth using the unrounded factor.

Maximum file errors were 0.0001973 in Humboldt Bay, 0.0001325 in the Bosporus and 0.0000711 in Mississippi–Atchafalaya. The required tolerance was 0.0001.

## Physics

Levels, flows, areas, depths and geometry matched exactly. The transport calculation passed. Rounding a wide range of values into a compact daily file caused the failures.

## Prediction

Historical replay of measured and modelled drivers with seven days of warm-up and two days of comparison. No forecast accuracy claim.

## Decision

Do not publish the unit change with the original compact encoding. Test the existing 32-bit format under the same limit.

## Limitations

The Golden Horn had no precipitation and the driver supplied zero runoff. Review that separate forcing issue.

No station evaluation or operational start selection ran in this replay.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new network salt results.
- 2026-12-27 · Results checked on 27 December UTC. Do not publish the unit change with the original compact encoding. Test the existing 32-bit format under the same limit.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-salt-replay-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-salt-replay-20261227.json)
