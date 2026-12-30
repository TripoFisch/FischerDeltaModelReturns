# Did a map offset change the New Hope flood evidence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ground-projection-photos-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Correcting floodplain positions changed 114 March classifications and 124 in April. The large retreat of water at New Hope is still evident.

## Question

Does using the source raster instead of the old map affect how we read historical floods?

## Method

Reclassify the six historical scenes on both grids and check the simulated boundary addresses.

## Measured

Count wet and dry cells and distances to the historical failure on each coordinate system.

## Results

On March 21, 1986, 2,402 cells were majority water on the corrected grid, compared with 2,422 previously. April 22 had 599 compared with 613. Both scenes covered all 3,024 cells. The counts of individual cells that switched classes were larger than the net changes.

Across the six tested scenes the number of disagreements on common usable cells ranged from 16 to 124. The same existing bank and eastern grid faces were selected in the hydraulic sensitivity experiment. The nearest modeled link was 2,131 m from the failure and even the nearest eastern edge was 642 m away.

## Physics

A flooded ground cell can straddle a real bank. Changes in sampled land and water fractions explain why local labels differ even when total flooded area changes little.

## Prediction

Reprocessing the photographs supports the broad retreat. It cannot confirm the timing or volume of the flood.

## Decision

Use source-grid coordinates for future field comparisons. Keep the old labels for reproducibility and reject a direct connection from the failure point to the nearest grid face.

## Limitations

Landsat labels represent the majority of usable pixels, with gaps counted separately. Raster cells are larger than some channels.

## Reproduction

Prepare the six image files and catalog as in new_hope_events_20261230. Run recheck.py with that private image cache as the single argument. Compare scene identifiers and digests before reviewing classification counts.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Use source-grid coordinates for future field comparisons. Keep the old labels for reproducibility and reject a direct connection from the failure point to the nearest grid face.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ground-projection-photos-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ground-projection-photos-20261230.json)
