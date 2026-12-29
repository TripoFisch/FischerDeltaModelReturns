# Where the line meets the marsh

California DWR's [agency catalogue](https://publish.data.ca.gov/dataset/dsm2-georeferenced-model-grids)
describes approximate locations. The April 16, 2026 release contains
files named for 2020. All six member hashes matched the existing
[geometry evidence](../salinity_matched_reference/geometry-audit.json).
The portal's permanent address redirects to a temporary download.
An initial request failed with HTTP 403 and a provisional alternate
address returned 404. The publication metadata confirmed the
permanent address and it subsequently supplied the matching archive.
No access tokens, time-limited links or source GIS files are copied
into this record.

## How the map is made

In python/fdmr_plugins/dsm2/grid.py, orient orders the line and
adds the two schematic nodes if the rounded endpoints differ.
This keeps neighboring routes connected on the map. Geometry then
samples up to 24 representative vertices. Repeating the production
algorithm recovered all 14 published lines exactly. Those lines can
be appropriate for display even where the resulting angles are
unsound inputs for a momentum equation.

The table reports the continuous vector proxy at 1 m surface
level in each representation. The display and full attached
lines include the synthetic node coordinates. Rounded omits
those coordinates. Native uses the original DWR projection.
Reduced holds the actual retained interior vertices and removes
only synthetic endpoints. Offsets are distances between exact
source endpoints and their schematic nodes before any exclusions.

| Channel | Up / down gap, m | Display | Attached | Rounded | Native | Reduced | Screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 462 | 28.84 / 84.19 | 7.610 | 7.610 | 5.091 | 5.110 | 5.091 | hold |
| 463 | 13.39 / 19.39 | 3.645 | 3.645 | 2.210 | 2.196 | 2.210 | hold |
| 465 | 102.77 / 5.61 | 4.329 | 4.329 | 0.702 | 0.704 | 0.702 | hold |
| 470 | 7.10 / 67.42 | 3.357 | 3.351 | 2.577 | 2.579 | 2.583 | hold |
| 474 | 9.37 / 8.67 | 1.046 | 1.046 | 0.867 | 0.867 | 0.867 | pass |
| 476 | 32.31 / 19.10 | 4.191 | 4.191 | 4.184 | 4.190 | 4.184 | hold |
| 477 | 4.60 / 18.15 | 9.334 | 10.415 | 8.782 | 8.812 | 8.636 | pass |
| 511 | 1030.31 / 0.98 | 3.725 | 3.725 | 0.302 | 0.300 | 0.302 | hold |
| 512 | 0.65 / 10.11 | 5.204 | 5.207 | 1.017 | 0.962 | 0.917 | hold |
| 513 | 10.72 / 0.20 | 6.472 | 4.580 | 4.576 | 4.575 | 6.367 | hold |
| 515 | 0.81 / 61.47 | 0.592 | 0.592 | 0.652 | 0.653 | 0.652 | pass |
| 516 | 22.36 / 16.93 | 4.983 | 4.965 | 2.616 | 2.629 | 2.623 | hold |
| 517 | 0.74 / 66.74 | 2.793 | 5.769 | 2.707 | 2.709 | 2.470 | hold |
| 522 | 71.46 / 19.86 | 7.302 | 7.302 | 1.651 | 1.649 | 1.651 | hold |

At 511 the 1,030 m approach was already clipped at the
registered narrow entrance. The opposite, roughly one-metre
join explains the dominant turn. The 513 difference comes
mostly from simplification. Rounded DWR coordinates are a
much smaller change. Reach 517 has an important interaction.
The display and raw source give similar totals, but attaching
the endpoints before simplifying more than doubles the proxy.
That sensitivity is not a trustworthy basis for physical loss.

## Independent visual check

The following links request the original [2022 USDA NAIP images
from California CDFW](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer).
Each square is centered on the strongest absolute first-mode
pressure diagnostic from the published line, before seeing the
photograph. The images are 760 pixels wide. The two narrow views
span 600 m. Others span 1,000 m. The coordinate pairs are
approximate easting and northing in EPSG 26910, in metres.
The source imagery is dated, and the visible surface cannot
supply submerged depth, current speed, head or gate state.

- [465 near 580890, 4219730](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=580390,4219230,581390,4220230&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image). A single broad, smooth curve. A narrow entrance is visible on the south bank farther east, with a road crossing. Through-flow under it is uncertain.

- [476 near 580310, 4226838](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=580010,4226538,580610,4227138&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image). A narrow, almost right-angle elbow between straight banks. A larger dark pool lies on the inside of the turn, separated by a strip of land. This is a physically credible sharp turn even though the original 10 m bed survey poorly resolves it.

- [477 near 580813, 4226266](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=580513,4225966,581113,4226566&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image). Two nearly parallel strips of open water flank an elongated parcel toward the west. The northern strip winds around a sharp double turn near the center. It approaches the straighter southern strip west of the large diagonal crossing. Whether both convey appreciable water and over what distance remains open.

- [511 near 597984, 4214858](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=597484,4214358,598484,4215358&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image). A gradual arc between engineered banks. The main channel continues through the center. No abrupt reversal is visible. The short join is about one metre, below one output pixel.

- [512 near 597591, 4216809](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=597091,4216309,598091,4217309&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image). A conspicuous structure across the channel southeast of the center. The main slough curves past adjacent ponds, with no near-reversal at the indicated endpoint. The source drawing and schematic node are both near the structure. The image cannot show how the gates were operated.

- [522 near 588590, 4226663](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=588090,4226163,589090,4227163&bboxSR=26910&imageSR=26910&size=760,760&format=jpg&f=image). A broad channel continues southwest to northeast past a narrower arm from the north. The arm could create a junction effect. The long main channel does not double back at the center.

## Reproduction

Use the registered [guest environment](recheck-guide.md).
In the public-data stage run `python -Bu axis_dwr.py` and
`python -Bu axis_orthophotos.py`. Verify the expected
member digests from the prior audit. In the offline stage
run `python -Bu axis_profile.py`. Window checks and native
geometry are outputs of independent code paths. The terrain
and source hash receipts are in the attached evidence. No
other DWR layers were used.
