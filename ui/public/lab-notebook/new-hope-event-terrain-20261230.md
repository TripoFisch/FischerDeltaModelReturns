# Can a finer survey trace a missing flood path without inventing a river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-terrain-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The finer survey reduced wet and dry classification errors on both March and April test dates. Requiring one continuous pond lost part of that gain.

## Question

Can present-day bare earth and mapped exterior water independently confirm where the documented 1986 failure meets the modeled floodplain?

## Method

Use the DWR i12 1986 record for district 348 and the nearest exposed model ground. Request USGS 3DEP on a 0.0001 degree grid across the tract. Compare the existing coarse bed and present survey. At the slip site find the nearest mapped Mokelumne water and the nearest active ground, keep the water mask fixed and require land paths through four-neighbor cells only. Check high points between exterior water, failure and the interior. Delineate connected low terrain on the interior side independently of calibrated bank openings.

## Measured

Report offsets, data source and vertical datum, local ridges, connectivity, the effect of resolution, and cells where water seen on 21 March is absent from a terrain-only connected low area. Test the missing path by a topographic bound, without prescribing a breach or changes in flood timing. Compare 21 March low terrain and independent Landsat wet area.

## Results

On 21 March the two spatial test halves gave 142 wrong cells with coarse terrain, 87 using fine terrain and 108 when only the main connected flooded area counted. On 22 April the counts were 204, 164 and 177.

The finer grid gave an equivalent loss of 8.81 cubic metres per second for the main recession. Counting only the largest connected wet area gave 8.88. The median absolute difference between current fine-cell averages and the model beds was 0.078 m.

A separate test failed. The nearest permanent-water polygon in the display layer was over two kilometres from the recorded slip. Its profile cannot represent the local river bank.

## Physics

Averaging the ground into a single elevation loses the partly flooded area inside a cell. Isolated standing water also matters.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Keep the partial-area calculation as a candidate for storage diagnostics. Check the omitted bank against independent hydrography.

## Limitations

The modern terrain is a present-day proxy. The coarse and fine estimates use the same levels from alternating spatial tiles. The shoreline mask does not establish the 1986 channel position.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Retrieve the fixed survey window with elevation.py, then run terrain.py after path.py and recession.py. Compare both tile directions.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-terrain-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-terrain-20261230.json)
