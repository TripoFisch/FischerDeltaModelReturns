# How we located the design openings

The [January 2021 DWR Bradmoor and Arnold monitoring plan, figure 1](https://neet.ecoatlas.org/upfiles/6548/Bradmoor%20and%20Arnold%20Monitoring%20Plan_AMMP_BradArnold_January2021.pdf#page=11)
contains a readable, 1910 by 1040 pixel design drawing on top of
a 2016 NAIP aerial image. Its outer openings are EB1, EB2, EB5, EB6
and EB8. The separate internal features marked IB were excluded.
The drawing identifies ditch blocks as well as levee openings.
The [project permit, page 4](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=193439#page=4)
specifies a southwest start at EB8. The
[resource district, page 5](https://suisunrcd.org/wp-content/uploads/Newsletters/2025_Newsletters/april25final.pdf#page=5)
reports five openings in 2022. No precise bed survey is assumed.

We paired ten physical landmarks on the unscaled figure with the
[2022 orthophoto](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.941,38.168,-121.893,38.206&bboxSR=4326&imageSR=3857&size=895,901&format=jpg&f=image).
The [receipt](design-location.json) records all pixel pairs, the
affine transform, each error on a landmark excluded from the fit,
the separate plan centers, shortest distances and source checksums.
The maximum excluded error of 13.52 m measures registration at these
landmarks. It does not include engineering tolerances or prove
construction at that exact point. Use at least 60 m location uncertainty.
The new figure overlays the registered points on the [independent June
2024 interpretation](map-method.md) with the same attribution,
projection and clipping. The original engineer's drawing and images
are accessible from the source links.

## Can the old 60 m grid reach those cuts?

Compare with all ten earlier opening locations. Then, on the same
393-cell terrain, test all open edges of cells with ground no higher
than 1.5 m. Eligible edges must face the water side of the design
tangent, with positive dot product between the two normals.
Locate the nearest edge, then use the closer endpoint of the same
neighboring modeled channel as the provisional junction. A cardinal
direction nearly perpendicular to the real bank, or a large inland
setback, is a warning that this pair alone cannot reproduce the throat.
[The distances](design-snap.json) are horizontal offsets to the edge
midpoint and cell center. In the figure the square marks the
corresponding cell center. It does not mark a proposed new outlet.

Use Nurse Slough for the northwest and southwest cuts, Denverton Slough
for the northeast and Little Honker Bay for the two southern ones.
There are five distinct nearest edges, but EB5 remains 200 m inland
and points nearly along the levee. Only EB2 is within one full cell.
The positions qualify for a finer terrain check, with no direct
reuse of those five nearest edges for a hydraulic trial.

## Reproduction

Reproduce the [previous terrain](bradmoor-ground-plan.md) and the
[habitat layer](map-method.md) first. Run `python -Bu fetch_design.py`
in the isolated public retrieval environment. Run
`python -Bu design_location.py` and `python -Bu design_snap.py` offline.
The design reader uses the sole embedded JPEG on page index 10
through pypdf. The photo geometry uses the same equidistant image
pixels as the preceding study. The subsequent lidar study independently
checks the newer surface around these five points. Only after that
study, run `python -Bu design_figure.py` to draw the combined evidence.
