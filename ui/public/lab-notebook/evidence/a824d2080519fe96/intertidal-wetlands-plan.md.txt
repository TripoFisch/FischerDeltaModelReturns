# Can a tide reach a mapped flat at the elevation recorded in the survey?

How much additional water is physically reachable through low passes on the historic Bay grid, and does the earlier static domain include land relative to the display map?

## Design

Use the existing 60 m survey and the same 300 m and 600 m pressure grids. Restore the exact 0.1 m connected depth support and every source patch before assigning additional landward area. Flood from these active pixels into adjacent mapped-water pixels with finite bed elevations using four-neighbour connectivity. For each destination choose the lowest pass through the intervening bed, with path length as secondary cost and stable source identifiers as tie breakers. Keep dry storage above the route threshold, without inventing trapped volume below a sill. Outer boundaries stay fixed. Report the original support outside the map separately.

Keep reachable wet pixels separate from disconnected ponds and unknown elevations. Include source support, disconnected area and reachable areas at mean water and rises of 0.5, 1, 1.5 and 2 m. Audit every original patch and compare the two resolutions. Verify a synthetic sill, disconnected water, a diagonal false connection and two alternative flow paths. Compare independent threshold-by-threshold connected components to the resulting flood levels.

## Evidence and decision

For a usable assignment require exact earlier IDs, pressure-cell counts, active area and volume within 10⁻⁶ relative. Require no double assignment, no unmapped new parcel and exact threshold membership against independent connectivity checks. Preserve all unresolved cases. No field water level serves as a threshold.

## Calendar and protection

Local numerical research on Sturgeon 2.1.3. Use only the previously archived Bay terrain and 2020, 2021, 2022, 2023 and 2024 tide and velocity data from bay_prism_20261229 and bay_shoal_20261229, with their existing clocks, survey masks and unavailable records. No 2025, C97, new historical requests or other protected holdouts. One CPU and 3 GiB on the designated local research guest. Use a separate run directory, keep private inputs outside Git and preserve all earlier files.

## Limits

The source grid has one vertical reference offset. A 60 m pixel cannot settle a narrow levee, culvert, gate or marsh channel, and a mapped water polygon can exclude seasonally inundated ground.
