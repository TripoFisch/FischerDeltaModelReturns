# Which kind of reach carries each upstream flow gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-fork-map-20261228.html) · Delta salinity · 2026-12-28 · completed

Sutter and Steamboat both turn almost 90 degrees out of the Sacramento. The earlier flow errors differed substantially.

## Question

Are the remaining flow misses at straight connectors, ordinary bends or junctions that need additional dimensions?

## Method

Extend the physical map inspection to the three northern Delta flow checks from the solver configuration (Sutter, Steamboat and Sacramento below Georgiana) and the NHDPlus main stem near Gridley. Use USGS or regional station listings. Evaluate terrain where available, channel direction through the gauge, distance to model junctions and branch orientation. Separate geometry supplied to the solver from background water polygons. No target series, changed settings or new forecast runs for this inspection.

## Measured

Report coordinate, map and elevation coverage limitations. Require a visible or documented split before identifying a candidate junction. Withhold any hydraulic interpretation that depends on a bed outside the terrain grid. No promotion on geometry alone.

## Results

On 200 m chords Sutter turned 85 degrees and Steamboat 87. The main river turned 17 and 5 degrees at those forks.

The Gridley gauge listing was about 47 m from the NHDPlus line. The Delta bed grid ends south of this location.

## Physics

The receiving sloughs turn sharply while the main river continues much closer to the incoming direction.

## Prediction

Map inspection only. The earlier large velocity oscillation at Sutter needs a paired comparison with Steamboat.

## Decision

Compare the two junctions with local momentum exchange and observations on both exits before changing resistance. Nothing was deployed.

## Limitations

A station coordinate may identify the instrument housing. Direction depends on the chord used. The map does not constrain the Feather River bed.

Maps show physical context. They cannot establish measured flow, salinity or model skill.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_channel_shapes_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Compare the two junctions with local momentum exchange and observations on both exits before changing resistance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-fork-map-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-fork-map-20261228.json)
