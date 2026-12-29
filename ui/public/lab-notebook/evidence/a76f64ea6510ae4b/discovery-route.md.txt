# What the three maps establish at Discovery Bay

## Answers

The [2022 aerial](discovery-lagoon.png) shows the eastern and
southwestern residential fingers have different open-water approaches.
The central lake is surrounded by roads. The July 2025 district
[levee and water quality map, Figure 10](https://www.rd800.org/water-circulation-zone-map)
also places a levee around the central water. In the
[July 2024 satellite image](node-197-sentinel.png) the dark channel
along the western edge leads to Sand Bay and on to the neighborhood
near DBD. The water at DBD is a blind finger at the southern end,
not the main Sand Bay channel. DBI is by the separate eastern approach.
These maps support an intervening open-water route through Indian
Slough. The district's documented pumps and siphons may provide
additional routes. Their directions and operating history remain unknown.

One tentative interpretation in the plan was incorrect. The small
gap in the earlier eastern survey does **not** identify the approach
to Lido Bay. The projection of the gap's inside end is still 431 m
from the Lido polygon and 141 m from the eastern polygon. The narrow
opening toward Lido Bay appears near pixel (526, 185) on the
1,000-pixel USDA image, west of the earlier gap. No new flow is
assigned through either feature. The geometry study does not
establish a continuous passage under any road.

## Audit

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
provide the four shoreline objects under ODbL 1.0. The
[receipt](discovery-lagoon-sources.json) identifies versions and
source URLs. The [point and topology comparison](discovery-lagoon-basins.json)
matches 644 of 645 prepared display points. One is outside all four.
No display point belongs to more than one polygon. Surface area
of the four mapped objects is 2.387 km². Their display sample area
is 2.322 km². The operational storage table is another independent
quantity and varies with elevation.

| Mapped water | Object | Area, km² | Display points |
| --- | --- | ---: | ---: |
| Western arm and southern fingers | [11837351](https://www.openstreetmap.org/relation/11837351) | 1.255 | 341 |
| Eastern marina arm | [4909024](https://www.openstreetmap.org/way/4909024) | 0.635 | 168 |
| Willow Lake | [1240908](https://www.openstreetmap.org/relation/1240908) | 0.321 | 85 |
| Lido Bay | [4908684](https://www.openstreetmap.org/way/4908684) | 0.176 | 50 |

Lido is 7.36% of the four areas combined. Willow Lake is 13.46%.
The southwestern model share is 66.40% of the combined exterior
arms and 52.57% of all four mapped waters. Neither number is a
measured share of volume. A polygon closure is a mapping boundary,
not a physical dam. The assumed connection in the operational
solver and the geographic area represented by a display sample
must be checked separately.

## Distance along water

[Raster path tests](discovery-route-map.json) start at the inside
of the earlier 588.47 m western mouth trace and end by DBD.
The 4 m center-weighted route takes 3,069.72 m inside, making
3,658.19 m in all. The 4 m shortest path takes 3,029.15 m inside.
The 2 m and 8 m centered routes take 3,069.24 and 3,062.41 m.
The 4 m path with twice the centering weight takes 3,099.78 m.
All pass the 10% length test. The 4 m endpoint snaps 8.92 m to
water, consistent with the land-side instrument coordinates.
One 4 m² sample in the 2 m raster is disconnected. All other
tested grid cells were assigned to a route station.

With the first and last 5% of the path omitted, the least doubled
clearance on the 4 m center route is 45.3 m and the median is 88 m.
The complete route reaches a single 8 m raster diameter at an end.
Neither value is a measured cross section. No single sustained
control is established from this map. The central partition uses
half the reach length. This allocates 37.22% of western area to
the front body, compared to 30.22% and 63.06% at the alternate
cuts. The central share differs by less than 0.12 percentage points
under 2 and 8 m cells.

## Scope

This work identifies where to test separate storage. It cannot
establish the time of travel or the water level in the western
approach. The source data do not identify a surveyed depth or
a real one-way hydraulic control. No new channel or pump has
been put into the live model.
