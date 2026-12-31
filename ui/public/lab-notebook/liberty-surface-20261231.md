# Which fraction of Liberty Island’s water can the northern arms reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-surface-20261231.html) · Forecast scoring · 2026-12-31 · completed

The upper third of Liberty Island contains far less than one third of its connected wet surface at mean tide. The previous equal-area assumption gave too much storage to that portion of the island.

## Question

Does mapped wet connectivity justify the original one-third split of storage at all stages?

## Method

Trace the interior from the historic aerial in ryer-storage and overlay the same 10 m DWR terrain used for ryer-terrain. Check five local tide levels, two ways of connecting wet pixels and a one-cell boundary change on either side.

Separate the upper third by distance along map north. Independently route each wet cell to its nearer connected shore by path length and by shallow-water travel time. Allocate each increment of the existing area curve once and independently verify total volume.

## Measured

Interior, below-water and connected area, isolated cells and active contacts at each tide. Northern participation by extent, shortest wet path and depth-weighted travel. Equal-stage storage before and after splitting.

## Results

The traced interior covers 18.01 km². The model display outline covers 12.85 km². At mean tide, the grid shows 12.26 km² under water and 12.15 km² connected, compared with 17.90 km² in the native storage curve. All 180,007 interior pixels have terrain values.

Only 5.68% of connected water lies in the northern third by area at mean tide. Only 0.23% is first reached from the northern contacts by either travel measure. Across edge and diagonal connectivity and one-pixel boundary changes, first arrival from the north ranges from 0.22% to 0.41%.

The earlier one-third division gave the north 5.97 km² at mean tide. Partitioning the original area increments gave 2.01 km² by northern extent and 0.077 km² by either wet travel measure. Each partition preserves the original area and integrated volume at equal water levels.

## Physics

The north is shallower. Much of the wet surface is connected more directly to the other mouths. A static first arrival is not a measurement of the full tidal exchange through each opening.

## Prediction

No station data were used here. Changes to tide and flow require a separate run with the same total storage, channel and clock.

## Decision

Keep the three conservative partitions for a separate network test. Do not enlarge or shrink the operational basin to match a display polygon.

## Limitations

Version 4.3 of the terrain includes historical surfaces. The interior trace and contact lines cannot resolve vegetation, culverts or dated changes. Distinct display, storage and terrain domains mean the apparent area difference could include omitted surroundings.

The area partition uses incremental connected cells while the geographic fractions use all connected cells at each tide. They answer different questions. Holding the last increment beyond the surveyed tide range adds uncertainty at extremes.

## Reproduction

With sibling studies and the terrain dependencies on the import path run marsh_grid.py ARCHIVE_BASE DEM_ZIP GEOMETRY_ZIP CDFW_FRAME NEW_OUTPUT. See sources in ryer-storage and ryer-terrain and the source hashes in partition.json. Copy only the two aggregate files and run verify_surface.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the three conservative partitions for a separate network test. Do not enlarge or shrink the operational basin to match a display polygon.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-surface-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-surface-20261231.json)
