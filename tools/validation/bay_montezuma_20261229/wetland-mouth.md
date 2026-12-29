# Montezuma Wetlands inlet on the slough north of the gates

The [2021 monitoring site overview](https://www.ecoatlas.org/upfiles/4137/Montz-Post-breach-Report-2021_FINAL_R_1.pdf#page=42)
places the Phase I breach on the west edge of the property north of
the salinity structure. I checked that description against public aerial
imagery. The [2022 post-breach report, page 5](https://ecoatlas.org/upfiles/6209/Montz-Post-breach-Report-2021_2022-0818.pdf#page=6)
counts roughly 500 acres opened in October 2020, excluding cells 5 and
12. The same report describes continued monitoring following the work.
See the [regional board description](https://www.waterboards.ca.gov/rwqcb2/board_info/agendas/2023/February/5_ssr.pdf#page=5)
for independent project context. The construction and planned acreage
differ from the opening studied here.

## What is visible

- In [the 2020 aerial service](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2020/ImageServer/exportImage?bbox=-121.906,38.065,-121.841,38.116&bboxSR=4326&imageSR=3857&size=1340,1340&format=jpg&f=image),
  a lighter continuous bank separates the slough from the internal cuts
  at image pixel 352, 326. The image service year alone does not fix
  the flight date or the state of every waterway in the tract.
- In [the 2022 view](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.906,38.065,-121.841,38.116&bboxSR=4326&imageSR=3857&size=1340,1340&format=jpg&f=image),
  an apparent connection crosses this bank to a branched interior.
  The control structure spans the slough near pixel 400, 596 in both
  images. Detaching the entire property from the gates is important.
  The low path serves channel 513 on the marsh side of the control.
  Roaring River Slough has its own intake.
- The [DWR terrain method](terrain-guide.md) confirms a low path
  across the bank on the 2025 surface, at the same place. A 40 m
  extension on each side yielded 27 m of continuous paths below
  +1.5 m NAVD88 and 23 m below +0.5 m. The path persisted with
  different test lengths and five metres of erosion. The water
  surface at approximately −0.42 m is a mapped plane. Neither
  water depth nor sill elevation can be read from it.

## Distances and interpretation

Pixel coordinates use the 1,340-pixel square returned in Web Mercator.
The opening is near 38.103636°N, 121.888925°W. Take the map fraction
along the nearest aligned reach and multiply by the hydraulic length.
At 1,905 m along 513 the entrance lies between its 1,546 m and
3,092 m computational sections. The nearest gate node lies too far
away for a direct attachment. Test any internal split separately.

For scale, flooding 500 acres over one vertical metre would displace
2.02 million m³. A sinusoid spanning that full volume every 12.42 h
would peak at about 142 m³/s. These are deliberately generous
accommodation scenarios. They assume the entire footprint responds
immediately. They cannot prescribe an actual flux through a 27 m
crossing. Existing implicit storage, agricultural drainage, tide
amplitude, velocity, invert and connections to future phases all
remain uncertain.

## Repeat

Follow [the earlier terrain setup](terrain-guide.md) and the
[hydraulic replay environment](pressure-guide.md). Retrieve the two
public image-service views with `fetch_east.py` and the independent
1-foot DWR tile with `east_origin.py`. The archive records service
parameters and checksums. Run `wetland_mouth.py` offline against
the two distinct 2026 geometries and all six monitoring tables.
A first run read all virtual sections at once and exceeded the small
helper memory limit. The final script reads every section in bounded
strips. It performs no flow calculation.
