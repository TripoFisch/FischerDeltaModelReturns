# Can a tide reach a mapped flat at the elevation recorded in the survey?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intertidal-wetlands-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The same 38.18 km² of mapped flats can be reached at some height on both pressure grids.

## Question

How much additional water is physically reachable through low passes on the historic Bay grid, and does the earlier static domain include land relative to the display map?

## Method

Use the existing 60 m survey and the same 300 m and 600 m pressure grids. Restore the exact 0.1 m connected depth support and every source patch before assigning additional landward area. Flood from these active pixels into adjacent mapped-water pixels with finite bed elevations using four-neighbour connectivity. For each destination choose the lowest pass through the intervening bed, with path length as secondary cost and stable source identifiers as tie breakers. Keep dry storage above the route threshold, without inventing trapped volume below a sill. Outer boundaries stay fixed. Report the original support outside the map separately.

Keep reachable wet pixels separate from disconnected ponds and unknown elevations. Include source support, disconnected area and reachable areas at mean water and rises of 0.5, 1, 1.5 and 2 m. Audit every original patch and compare the two resolutions. Verify a synthetic sill, disconnected water, a diagonal false connection and two alternative flow paths. Compare independent threshold-by-threshold connected components to the resulting flood levels.

## Measured

For a usable assignment require exact earlier IDs, pressure-cell counts, active area and volume within 10⁻⁶ relative. Require no double assignment, no unmapped new parcel and exact threshold membership against independent connectivity checks. Preserve all unresolved cases. No field water level serves as a threshold.

## Results

A uniform 0.5 m rise connects 20.89 km² of additional water. A 1 m rise connects 30.62 km². At 2 m the result reaches 38.03 km².

Independent connected components confirmed all five thresholds. The assignment left 103.52 km² of finite mapped parcels disconnected. It preserved 8.14 km² of original wet area outside the display mask.

## Physics

The highest bed along each route constrains inundation. Some disconnected wet areas may be behind gates or on another part of the network.

## Prediction

No forecast performance is inferred from the map.

## Decision

Keep these paths for registered storage tests. Preserve unsupported ponds as a separate set.

## Limitations

The source grid has one vertical reference offset. A 60 m pixel cannot settle a narrow levee, culvert, gate or marsh channel, and a mapped water polygon can exclude seasonally inundated ground.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep these paths for registered storage tests. Preserve unsupported ponds as a separate set.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intertidal-wetlands-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intertidal-wetlands-20261229.json)
