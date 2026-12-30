# How far is the ground display from its elevation grid?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ground-longitude-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

New Hope floodplain markers were up to 83 metres west of their elevation cells. Calculating their positions from the original terrain rectangle removed the discrepancy.

## Question

Are water-level boundary faces and reported cell centres using consistent geographic positions?

## Method

Reconstruct grid spacing from the generation procedure and compare the two coordinate conversions.

## Measured

Check position and orientation at all ground cells, projected bank faces and synthetic latitudes without changing hydraulic values.

## Results

The old fixed longitude scale put 2,705 of 3,024 New Hope centres more than half a 99.9 m cell away. The median offset was 60.93 m and the maximum 83.08 m. West of Snodgrass reached 37.02 m and McCormack-Williamson 50.42 m.

After the correction all 3,726 centres across the three grids agree with their elevation grid to within a millimetre. The existing surveyed-grid bank addresses were already within 0.08 m of the reconstructed face locations. Cell ordering and solver geometry stayed unchanged.

All 42 ground, transport, publication and projection tests passed. Synthetic tests include southern and northern latitudes, partial raster rows, legacy pools and a mismatched source rectangle.

## Physics

Terrain generation uses the cosine of the source rectangle's central latitude. The display conversion used a constant longitude scale for 38 degrees. Reusing the source scale restores the grid positions without changing water mass.

## Prediction

These distances test internal registration of the map with its elevation raster. They do not measure the accuracy of the real shoreline or predict a flood.

## Decision

Keep the correction for terrain published with a matching source rectangle. Preserve the legacy convention for ordinary pool grids and unrecognized sources.

## Limitations

Already generated map files keep their earlier positions until regenerated. Older scientific studies using Block.where without the new argument still use their original coordinate convention.

## Reproduction

From the repository root run probe.py with legacy and published separately, then run python -m pytest python/tests/test_ground_projection.py python/tests/test_solver_publish.py. Check the order digests and all terrain centres against the source rectangle.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep the correction for terrain published with a matching source rectangle. Preserve the legacy convention for ordinary pool grids and unrecognized sources.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ground-longitude-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ground-longitude-20261230.json)
