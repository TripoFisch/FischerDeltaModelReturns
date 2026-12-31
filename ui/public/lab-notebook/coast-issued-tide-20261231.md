# Does the Pacific grid reach the Point Reyes tide gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coast-issued-tide-20261231.html) · Forecast verification · 2026-12-31 · running

The station is too far from the Bay mesh. Its nearest Pacific node is about 867 metres away.

## Question

Can we follow the actual offshore forecast there without moving the Bay grid or assigning a convenient gauge?

## Method

Use the closest retained coastal node only when the Bay grid misses by more than 2 km. Apply the same distance limit and publication clock. Check the forecast clock and the mapped water side before using the result.

## Measured

Distance, available hours and change in level over one hour.

## Results

The closest Point Reyes node on the clipped Bay grid was 2,929 metres away. The Pacific grid placed node 759 about 867 metres from the gauge on the ocean side of the cut. Its issued map contained 336 distinct hourly levels. The coastal extension began on 2 January 2027 at 04:00 UTC.

The six original Bay series remained identical when the coast was added. Nine tests passed, including the separate offshore score. An attempted second capture returned the original receipt. The first capture is ineligible for the coastal test.

## Physics

The Pacific node and hourly series meet the support conditions. Interpolating three-hour source values could smooth a rapid tide.

## Prediction

No paired observations yet. The map coverage check alone cannot establish skill.

## Decision

Include the coastal reading prospectively as a separate Pacific check. Leave the original Bay forecast and scores intact.

## Limitations

The source for the Pacific changes in three-hour steps. The map estimates intermediate hours. This tests local change in level.

## Reproduction

Run check_grids.py in the model root with the project environment and the companion study on the import path. Place private copies of both retained meshes and the gauge store in the adjacent mesh-history directory. Only the clock and geographic support summary are public.

## Record history

- 2026-12-31 · Recorded the known distances and registered the fallback before reading the coastal levels.
- 2026-12-31 · Checked the coastal node, both grids together, unchanged Bay series and first-issue receipt protection. Enabled capture on future publications.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coast-issued-tide-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coast-issued-tide-20261231.json)
