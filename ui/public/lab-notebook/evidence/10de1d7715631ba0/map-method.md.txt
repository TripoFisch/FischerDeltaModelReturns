# The June 2024 survey and the five trial openings

The redrawn [Bradmoor marsh map](bradmoor-2024.png) shows what the survey
resolves. A, B and C mark possible routes. The circles and diamonds are the
two earlier hydraulic scenarios. Neither set of symbols gives the actual
as-built opening positions.

## Source and changes

California Department of Fish and Wildlife, VegCAMP, [Vegetation, Suisun
Marsh 2024, ds3221](https://services2.arcgis.com/Uq9r85Potqm3MfRV/arcgis/rest/services/biosds3221_fpu/FeatureServer/0), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [source metadata](https://www.arcgis.com/sharing/rest/content/items/0ce5b36614a14648899117da1be21f69/info/metadata/metadata.xml?format=default&output=html)
and the [2024 update report, issued October 2025](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=232836#page=27)
describe interpretation from aerial photographs. Figure 14 identifies
intentional flooding of the island. Locations and hydraulic implications
in this study are our inferences. We clipped the source polygons, projected
them to NAD83 UTM 10N, combined map classes, requested a 1 m reduction
of boundary detail, and added our island outline, test openings and
inferred paths. The map is for this experiment.

## Method

The previous [Bradmoor study](bradmoor-ground-plan.md) fixed a
2022 shoreline and the 393 ground cells before this layer was used.
The first survey screen found many crossings of individual contour
lines. A slough can follow a levee for hundreds of metres. Intersecting
a single contour can therefore overcount its physical openings.

A first direct geometry test ran out of the 248 MiB diagnostic allowance
without returning a number. The completed check uses a 1 m grid inside
the same survey. Work with adjacent cells sharing a face. Require a
water path to reach 20 m inside the original polygon, and repeat at 40 m.
Remove one, three and five cells from the water boundary before tracing
paths. Extend back out by the same amount at the mouth. Allow an extra
3 m of positional uncertainty because two boundaries were simplified to
1 m tolerance and the raster rounds their positions. Group neighboring
contacts within a three-cell dilation. Report all contacts and distinguish
those retaining a five-metre span. The mapped span of an intersection
cannot determine the hydraulic width or depth at low water.

The strict test uses tidal open water only. Next allow tidal ditches.
Finally include tidal mudflat. The last two categories can dry out and
their mapped vegetation cannot prove present tidal operation. Our first
screen therefore has priority. Brown on the map uses the source's
non-tidal habitat classification, which includes the central upland.
There is no dedicated berm survey here. The permit describes both
opening levees and **blocking** some ditches. In particular, direct
contact with a ditch cannot prove through-flow. The grid also contains
about 4.13 hectares whose map class is non-tidal. The solver permits a
cell to dry. Whether those particular cells flood in a trial is a
separate question.

## Reproduction

Use the prior terrain and grid. Run the retrieval in isolated networked
scratch without access to the research packages. Run the other
commands offline in the Bay validation environment with Pillow, SciPy,
NumPy, pyproj and Shapely.

```sh
python -Bu fetch_vegetation.py
python -Bu map_survey.py
python -Bu map_contact.py
python -Bu map_comparison.py
python -Bu map_figure.py
```

The [survey receipt](map-survey.json) gives raw URLs and response
checksums for the polygon groups. Revisions to the public layer can
change these records. The [contact audit](map-contacts.json) gives
every route on both inner rings. The [layout comparison](map-comparison.json)
gives distances to both sets of prior points and to nearby model
junctions. No new satellite data were inferred from this polygon map.
