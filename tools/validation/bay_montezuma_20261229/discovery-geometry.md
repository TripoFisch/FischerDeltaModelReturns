# Indian Slough and Discovery Bay

## Published and modeled connections

California's [site sheet for Indian Slough, pages 3 and 4](https://filelib.wildlife.ca.gov/Public/OSPR/WebMapping/ACP/dfg_ospr_acp2/pdfs/sensitive_sites/2-922-A.pdf#page=3)
identifies east and west channel entrances at Discovery Bay. Its
incident planning material is useful evidence that the two entrances
exist. Equipment lengths in that document are not surveyed widths.
Reclamation District 800's [2025 preliminary engineering report, p. 18](https://www.rd800.org/files/d29943d4b/1b%2B-%2BEx%2BB%2B-%2B2213000%2BRD800%2BPreliminary%2BER%2B2025%2B0814%2BFINAL.pdf#page=18)
describes pumps and siphons for water quality circulation. The [district
map](https://www.rd800.org/water-circulation-zone-map) identifies areas served.
This evidence does not establish a one-way gate at the eastern
navigation channel. It also does not rule out submerged controls or
different losses in opposite directions.

Both frozen 2026 model packages have the same opening table. The
Discovery Bay storage curve has 14 levels. At node 197, between
channels 237 and 238, the effective opening area is 1,125 ft² into
the pool and zero out. At node 198, between 238 and 239, it is
1,125 ft² in both directions. Neither is a separately operated
gate in these tables. Each node has modeled diversion, drainage
and seepage. The one-way law is an assumption about a hydraulic
connection. Treating a computational coefficient as surveyed
geometry, or the model's sign restriction as a verified field
procedure, would be unjustified.

## Image and terrain checks

The 2022 USDA NAIP aerial images via CDFW show [the eastern entrance](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=623350,4197280,624550,4198240&bboxSR=26910&imageSR=26910&size=1500,1200&format=png&f=image),
[the western entrance](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=621900,4196700,623100,4197660&bboxSR=26910&imageSR=26910&size=1500,1200&format=png&f=image)
and [the surrounding waterways](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=620500,4194200,625500,4199200&bboxSR=26910&imageSR=26910&size=1800,1800&format=png&f=image).
Docks and a broad channel are visible to the east, with no obvious
surface barrier across the water. A narrow sinuous route follows
the western shore. A small third gap along the dividing island is
uncertain. Do not count it separately. The
[22 July 2024 Sentinel-2 excerpt](node-197-sentinel.png) contains
modified Copernicus Sentinel data (2024). It shows a connected
residential waterway pattern and the larger bend, but cannot identify
any device. The [image receipt](node-197-sources.json) preserves
the original aerial URLs, times, projected boxes and hashes. The air
photos use NAD83 UTM 10N, and Sentinel uses WGS84 UTM 10N.

For all frozen traces we checked the [10 m DWR terrain grid](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d/download/dem_delta_10m_20250312.zip).
Near the residential canals the DEM stops. The eastern line had
228 unsupported one-metre samples out of 615. The western line had
157 out of 589 and passed over some mapped high ground. At a
+1 m NAVD88 test surface, 23 of 44 eastern and 22 of 42 western
cross sections were usable, below the 70% requirement. Four independent
10 m translations did not resolve coverage. At the hypothetical gap
only one of 11 worked. The full [geometry record](node-197-geometry.json)
distinguishes missing cells, high bed and overlong transects. A missing
elevation is not evidence of dry land.

Withhold the area-weighted physical opening. Do not shift the
centerlines until the sections look better. Compare unchanged opening
coefficients in both directions and an alternative that conserves
the sum in each direction, with the historical pool volume unchanged.
Use the lengths of 614 and 588 m only as approximate flow distances
for the separate inertia experiment. Test spatial uncertainty against
[the two instruments](discovery-measurement.md).
