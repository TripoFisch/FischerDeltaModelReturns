# How much marsh can fill and drain behind the Montezuma breach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-inlet-area-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A path through the eastern restoration appears in all three terrain grids. Only part of the project area connects at ordinary test elevations. Narrow cuts change how much can fill, and a separate path may continue east.

## Question

What proportion of the eastern site has an apparent surface connection to the first tidal opening, and is that stable across resolution and bank assumptions?

## Method

Trace the apparent restoration envelope on the earlier aerial image before reading new elevations. Compare three resolutions and identify connections, dams, low-water limitations and any apparent cross-road path.

## Measured

Connected ground area by level, isolated low pockets, western and eastern coverage, effect of resolution, bank contraction and corridor narrowing, and a conditional storage integral.

## Results

At +0.5, +1.0 and +1.5 m NAVD88, the 6 ft grid gave 17.2, 32.0 and 83.0 connected acres. At +1.0 m another 55,305 m² of ground lay below the level but disconnected. At +1.5 m that grew to 97,804 m².

Testing 4, 6 and 8 ft pixels and suppressing narrow paths gave 21 to 42 acres at +1.0 m and 26 to 83 at +1.5 m. Both missed the 10% agreement limit. Moving only the outline ten metres in or out had much less effect. None of the nominal tests exceeded the 630-acre site ceiling.

The main channel reaches the eastern mask edge. A second test outside that mask connected the probes across the apparent road on every grid at +1.0 and +1.5 m. This could be an open continuation, a bridge or treatment of water in the terrain product. It does not establish an invert or operating rule.

A flat surface near −0.42 m covers about 69,000 m². It is a poor basis for submerged depths. The 6 ft terrain curve integrates to roughly 229,000 m³ between −0.5 and +1.5 m, including extrapolation across that plateau. The actual tidal prism remains unmeasured here.

## Physics

Most of the traced interior is isolated or above these levels, and narrow waterways determine whether higher ground can flood. Some of the enclosed area could be impounded as levels fall.

## Prediction

No tidal response or water quality was predicted. A static surface does not measure how quickly the marsh fills or drains.

## Decision

Withhold a single storage curve. Carry the mapped and narrow-path endmembers into isolated hydraulic trials. Check the eastward connection before assigning any extra storage beyond this footprint.

## Limitations

This is static hydroflattened topography. Bed depth, culverts, hydraulic delay and fully wetted acreage remain unresolved until independently supported.

## Reproduction

Run fetch_inlet.py using the established zone2.json and 2022 photo registration. Run inlet_area.py 6, then 4, then 8, then report. Each JSON stores the requested grids and original response hashes. Run inlet_figure.py to render the map and curves.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Rejected one deterministic storage curve. The 2025 hydroflattened terrain cannot establish underwater depths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-inlet-area-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-inlet-area-20261229.json)
