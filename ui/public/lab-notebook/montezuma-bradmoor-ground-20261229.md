# Can five restored openings at Bradmoor store enough tide to matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bradmoor-ground-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A conservative interior grid at Bradmoor can store about 1.07 million m³ over a one-metre tidal excursion. Five documented openings make it worth testing how much exchange actually reaches the gates.

## Question

How much island interior can connect to the tide without reusing a modeled slough or a managed wetland?

## Method

Trace the island inside its banks on 2022 aerial photography. Exclude existing channel widths, reservoirs, upland and any previous flood grids. Use surveyed terrain and the smaller documented restoration acreage as an upper bound.

## Measured

Compare connected area, tidal fill and an optimistic exchange rate. Record approximate locations and uncertainty of each candidate opening.

## Results

No named Bradmoor pool or active flood grid spanned the candidate area. Existing channel widths and separation margins excluded seven of 542 interior cells before the elevation, acreage and connectivity checks. The final grid contains 393 cells, each 60 metres square.

At +0.5 m the area below the trial water level was 0.35 km². At +1 m it was 1.30 km² and at +1.5 m it was 1.36 km². The change in volume between the low and high levels implies a sinusoidal peak near 76 m³/s if the basin could follow the tide freely.

The two provisional layouts place five openings 10–114 m from their selected bank targets. The corresponding graph nodes lie roughly 260–940 m away, so precise local velocities and travel times cannot be inferred.

An initial grid check detected clipping at the edge. Expanding the computational rectangle kept the same cell positions and fully enclosed the mapped interior before the measurements.

## Physics

The documented restoration has enough potential storage to merit testing. The wet volume and exchange rate depend on actual sill elevation, internal drainage and channel access. Nearby managed land remains outside the grid.

## Prediction

A static volume difference does not demonstrate improvement at a gauge. The two-dimensional routing test is registered separately.

## Decision

Test two layouts in the research solver only. Withhold operational changes until modern breach positions and elevations can be verified.

## Limitations

The known five breaches and permitted dimensions constrain the experiment. Exact modern breach coordinates and water levels are unavailable. No restoration area is assumed fully flooded.

## Reproduction

With the same bed grid and package inputs as the axis study, run bradmoor.py survey followed by bradmoor.py shape.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked the model footprint, estimated active storage and froze the two candidate opening layouts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bradmoor-ground-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bradmoor-ground-20261229.json)
