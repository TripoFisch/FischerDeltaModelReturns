# Do Discovery Bay’s two entrances reach the same water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-route-20261229.html) · Suisun Marsh · 2026-12-29 · completed

DBI and DBD are on different arms. DBD is reached through the western entrance, followed by about 3.07 km through connected canals. A common instantaneous water surface misses that route.

## Question

Does the tidal route to the station pass through the eastern mouth, the western one or a common water body?

## Method

Separate the four mapped polygons using dated orthophotography and the district levee map. Trace surface-water paths and account for the implied amount of tidal storage in each.

## Measured

Arm and station distances, connected path lengths, storage area fractions and mapping uncertainty.

## Results

Mapped western and eastern areas are 1.255 and 0.635 km². The map’s other two waters are Willow Lake and Lido Bay. The levee map distinguishes Willow Lake and the residential bays. Aerial evidence cannot exclude pipes or operating controls.

The public instrument locations are 8.1 m from the western polygon at DBD and 11.1 m from the eastern one at DBI. The connected route to DBD after the western entrance measured 3.062–3.070 km at three raster sizes. An initial guess that the small eastern gap identified the entrance of Lido Bay failed the location check.

At the midpoint by channel length, 37.22% of western area lies toward the entrance. The modeled volume corresponding to these areas is unknown.

## Physics

A separate western tidal response has physical support. The residential areas can also exchange through controlled circulation. The evidence cannot establish specific discharges or independent lake volumes.

## Prediction

This is a route and measurement audit without a forecast test.

## Decision

Test western storage separately, preserve the original total water and disclose the treatment of unresolved lakes. Use no new operational pathway.

## Limitations

OpenStreetMap shorelines do not measure depth or permission to navigate. A levee description does not establish siphon operation.

## Reproduction

Verify the four map receipts and run discovery_lagoon_basins.py, then discovery_route.py. The second driver compiles and tests its isolated path solver.

The mapped paths use projected coordinates in metres. The district map is linked through the district website and omitted from the copied material.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Closed after checking full map objects and five path alternatives. Corrected the Lido Bay location.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-route-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-route-20261229.json)
