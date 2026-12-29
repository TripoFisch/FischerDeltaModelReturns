# How much low ground is connected behind the Montezuma levee?

Registered 29 December 2026 UTC. The small entrance strip and
older photographs are already known. Before looking at the new
site-wide elevations, trace a mask from the 2022 NAIP view. The
[post-construction review](inlet-evidence.md) identified 630 acres
as the largest contemporary project footprint supported in this
study. The 2025 surface is static DWR terrain only, published in 2026.
No 2025 time series, private holdouts or model flow results.

## Projection and eligibility

Use the [image registration](wetland-crossing.json) with the
1340-pixel, north-up image fitted to the existing square Mercator
box. Pixel points in `inlet_marks.py` bound a visible group of
marsh parcels by the eastern slough bank, the north road and
the eastern and southern perimeter causeways. This is an
observational envelope, not a surveyed property boundary. Include
parcel interiors with no pre-existing water classification.
Identify test points in the entrance, west, north, southern and
eastern cells and across the east road. Identify whether there is
apparent exchange into that last external area. Do not add it to
modeled storage. Freeze this mask before terrain analysis.

Project directly to NAD83(2011) California Zone 2 in US survey feet.
Read the same DWR 2025 surface as the earlier mouth study. Sample
using 6-foot cells, with 4- and 8-foot comparisons, nearest-neighbor
service raster. Check datum, bounds and pixel sizes. Use nominal
surface elevations in metres NAVD88. Exclude missing values, report
coverage and stop if any tile has less than 99% valid support in
the polygon. If a service prohibits the requested size, subdivide
without changing grid spacing. Save dates, URLs and original bytes'
hashes. No direct redistribution of imagery.

## Fixed sensitivity checks

Require four-neighbor connection from the visually fixed inlet
position within 10 m of its nominal location. For stages from
−0.5 to +2.0 m at 0.1 m steps, report the connected fraction
and area, the area of all eligible pixels and any impounded interior.
Use the mean of adjacent connected areas times 0.1 m to integrate
a possible storage curve. Check differences with the wet mask
reduced by a nominal 5 m then buffered only into the original
mask. Require a path at +1 m and +1.5 m on all three rasters.
Record whether a path survives near the external pond east of
the causeway. Test the unmasked raster in a narrow corridor across
that causeway, without allowing a path around it.

Repeat inside a 10 m contraction and expansion of the visible
mask. Exclude outside slough pixels in the primary run. An expanded
boundary can capture exterior water or ground. Report that as
a diagnostic rather than adding it to the nominal mask.
Record where the mask cuts inundation and whether the available
area is sensitive to individual connections. Do not treat a
disconnected diked compartment as active storage. Flag differences
over 10% in connected area at +1 and +1.5 m across either spatial
resolution or eroded-mask checks. If they occur, withhold a single
effective area and report geometrically distinct endmembers.
If integrated connected area exceeds 630 acres, limit an endmember
to the source ceiling, mark the excess as unverified and do not
present it as an additional measured compartment.

A water-surface plateau represents mapped open water, not a
submerged bed. Flag large repeated elevation values and identify
sensitivity below any such surface. Do not infer a dry intake
from a hydroflattened platform. Any storage, residence time or
flow experiment requires a separate registration and independent
unchanged-system checks.
