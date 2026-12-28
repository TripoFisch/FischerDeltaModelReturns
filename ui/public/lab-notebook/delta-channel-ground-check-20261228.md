# What shape are the actual channels at the weak Delta gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-channel-ground-check-20261228.html) · Delta salinity · 2026-12-28 · completed

Two salt gauges sit on S-bends. At Victoria a single model link represents two canals. The Emmaton bed follows the model trace where the display polygon is missing.

## Question

Do measured banks, channel curvature and cross sections support treating these as simple single channels?

## Method

Inspect mapped banks, existing directed traces where available, physical aerial or government mapping, gauge locations and DWR cross-section profiles. Focus on Bacon Island, Highway 4, Victoria Canal, Middle River, Emmaton, Holland Cut and First and Second Mallard, with Collinsville and Port Chicago as successful comparisons. Check reach length, nearby branches, tidal depth variation and available cross-section geometry. Separate real mapping, solver data and uncertainty. Document data provenance, dates and limits. Rebuild the repaired historical water fields for subsequent tests and require exact water hashes.

## Measured

Do not change paths from the map alone. Use direct geometry or label missing support. Choose a local physical model only where the geometry supports the mechanism. Do not infer actual velocities, sensor depths or a surveyed thalweg from imagery.

## Results

Bacon Island and Highway 4 each reverse direction between successive turns. First and Second Mallard have multiple sharp turns and narrow channels.

At Emmaton all 20 axis points sampled below 0 m NAVD88. None fell inside the regional display polygon. At Victoria 4 of 20 fell inside that polygon.

The Collinsville trace doubles back despite an open estuary. Exclude that apparent turn from local bend forcing.

## Physics

Bed sections support distinct transport paths in the broader rivers. A station coordinate can describe the bank or the facility.

## Prediction

The four repaired water fields reproduced their archived digests. This is a geometry check.

## Decision

Use the surveyed shapes to choose trials and keep existing water paths. Nothing was deployed.

## Limitations

Ten-metre terrain can miss narrow channels and gaps. Reference planes at 0 and 1 m are assumptions. Mapped water is display evidence.

Maps show physical context. They cannot establish measured flow, salinity or model skill.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_channel_shapes_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Use the surveyed shapes to choose trials and keep existing water paths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-channel-ground-check-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-channel-ground-check-20261228.json)
