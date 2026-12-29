# What water does the Tom Paine instrument sample?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-map-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The instrument is on a north-bank pump platform at the covered head of Tom Paine Slough. Even a 50 m location error keeps it inside the same 197 m model cell.

## Question

Is TPP in a channel cell, at the mixed terminal or on a different physical branch?

## Method

Compare agency instrument locations, shoreline and imagery with the actual source geometry and the modeled station.

## Measured

Georeferenced distance, channel position, bank and gate support, and spatial uncertainty.

## Results

California's TPP and B95425 conductivity coordinates project 19.77 m along channel 185 and 11.62 m off its axis. The original stage-table location is 12.6 m away. The separate telemetry position is 91 m east across the road.

The 2022 aerial image shows a structure at the documented platform. Both that image and the July 2024 Sentinel scene show the bend. The satellite cannot resolve the sonde or prove a buried hydraulic connection.

The existing 177 ft location assigns the head node 45.1% of the reading. Moving the same interpolation to the surveyed station coordinates would assign it 79.9%. No other modeled channel comes within 900 m.

## Physics

The first channel cell has physical support. Location and imagery alone cannot tell how much terminal water reaches the instrument, or establish the field error of this gauge.

## Prediction

No measured conductivity values were inspected in this study. The location check cannot establish predictive skill.

## Decision

Keep the gauge on channel 185. Test finite-volume sampling and map-based interpolation separately with the same inventory and unchanged flows. Keep the present station as the control.

## Limitations

Coordinates describe a monitoring site. Water depth, flow direction and mixing cannot be recovered from a plan view.

## Reproduction

Use the April 2026 DWR geometry verified in the source-axis study. Run tp_map_sources.py and tp_map_image.py for public metadata and imagery, then tp_map_points.py offline.

Use NAD83 UTM 10N for the DWR shape and aerial images. Reproject sample points into WGS84 UTM 10N for the Sentinel chip. The metadata conflict over the scene offset is retained under both conventions. No pixel classification enters the result.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified the instrument against the state registry, DWR work plan, historical centerline, USDA imagery and a dated Sentinel-2 scene. Preserved both satellite offset interpretations and separated the site finding from any operator test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-map-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-map-20261229.json)
