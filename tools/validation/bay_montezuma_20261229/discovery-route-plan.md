# Which portions can exchange directly during a tide?

Registered 29 December 2026 UTC before area calculations, new simulations
or west-arm phase checks. Separate follow-up to the
[lagoon protocols](discovery-lagoon-plan.md).

## New independent evidence

The [2022 USDA photograph](discovery-lagoon.png) and
[July 2024 Sentinel-2 scene](node-197-sentinel.png) show two different
sets of fingers extending from Indian Slough. One set opens by
the main marina on the east near DBI. DBD lies at the far end of
a southwestern residential finger on the other set, reachable by
water through Sand Bay on the west. The central water lies between
roads and housing. The small north gap in the [earlier survey](discovery-geometry.md)
appears to supply Lido Bay separately, not to connect the other two.
The central waterway is Willow Lake. Also inspect the
[interior aerial](discovery-inner.png).

[Reclamation District 800, Figure 10, July 2025](https://www.rd800.org/water-circulation-zone-map)
draws a levee around the central lake and golf-course area.
The district explains that siphons and pumps serve these waterways.
Its map is a service classification. A district boundary is not
necessarily a levee. Follow the separately drawn levee alignment.
Do not assume station operation, culvert states, lack of pump
exchange or that pressure propagates freely across the interior roads.
The source receipt contains the image URL served on the district page
and its digest. Although that address contains a PDF name, the response
was an image. Do not redistribute the district map.

## Fixed geometry audit

Use the [four OpenStreetMap objects](discovery-lagoon-sources.json)
identified in the original pool display. © OpenStreetMap contributors
[ODbL 1.0](https://www.openstreetmap.org/copyright). Preserve links,
versions and hashes. Check topology in NAD83 UTM 10N. Record the
bounds, nearest edge, distances, area and coincident or disjoint
positions independently. Where mapped edges close an entrance for
a polygon do not mistake this for a physical levee. Use the fixed
DBI and DBD coordinates. Use the two registered traced endpoints
on the interior side and the two adjacent points of Indian Slough.
Assign an arm to the supporting polygon nearest its interior endpoint.
Require the same western polygon at DBD and a different eastern one.
Compare original gridded display points against the four polygons.

Trace a continuous intrabasin route from the interior end of the
west trace to DBD through navigable surface water. Exclude Willow Lake
and the eastern arm. Do not run a fictitious open-water channel
through the levee to get to DBD. Lido Bay is a separate small mouth
and remains excluded for the primary response. Report its relative
area. Compute the shortest within-polygon path on a 4 m raster
and an alternative favoring the center by a factor
1 + [12 m / (clearance + 4 m)]² in edge cost. Use 8 neighbors
without cutting blocked corners. Project start and end to the nearest
wet raster centers and require both within 100 m. Check 2 and 8 m
grids and one doubled centering penalty. Record length, least
supported width and whether the same route survives at the tested
resolution. Use 4 m center path as the main distance provided it
remains connected and within 10% of the alternate centered lengths.
Keep the full traced mouth distance from the earlier study separate.

Use equal-area wet cells to apportion western storage. Assign each
cell to its nearest reachable location on the primary center route
by geodesic distance within water, never by crossing a housing finger.
Use the first sustained constriction as a mapped two-body partition
only if unambiguous. Otherwise use the midpoint by path length and
repeat at one-third and two-thirds. Count front and inner areas.
Preserve the western storage share exactly across each partition.

## Hydraulic meaning of these controls

A common reservoir cannot be subdivided simply by changing its
connector without affecting its total water. Keep a complete inventory
by splitting every original volume-table row in fixed ratios. Use
the mapped western area as a fraction of the sum of western and
eastern area first, and then of all four to bound unresolved allocation.
Neither assumption drains the isolated lake into the western waterway.
Separately report the shares that remain outside the western experiment.
Do not sum water twice. Only the western component will be forced
in the uncoupled trials. Assume no direct exchange across the
interior divide for this sensitivity. This is a conditional hydraulic
control rather than an operating recommendation. The official circulation
system would need a separate source term before such a topology
could replace an operational model.

The new geometry supersedes the proposed two-sided common forebay
as a physical route. Keep the latter only as an abstract sensitivity
if useful. Preregister the resulting western reach equations and
separate structure controls after the geometry evidence. Preserve
the [common criteria](discovery-lagoon-plan.md). No simulated
improvement can establish a connection, a measured depth or an
operating rule.
