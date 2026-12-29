# Can the 2025 topographic survey resolve all five restored openings?

Registered on 29 December 2026 UTC. No new hydraulic simulation, time
series, measured discharges or EC readings enter this study. Never open a
2025 research archive or a protected date. Use only public **static
terrain** from [DWR's December 2026 release](https://publish.data.ca.gov/dataset/2025-san-francisco-bay-delta-lidar).
[Zone 2](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone2_Hydroflattened_2025_LIDAR/ImageServer)
uses one-foot pixels and NAVD88 heights in US survey feet. The acquisition
ran from August 22 to October 6, 2025. Water has been flattened in the
surface model. Its height can indicate a possible path and cannot be
used as a submerged bed elevation. Foliage, thin levees, shadows, edited
shorelines and water planes all limit the inference.

## Evidence already visible

The registered 2021 DWR design tied to the 2022 orthophoto with a maximum
13.6 m error when withholding each of ten landmarks. EB1, EB2 and EB8
lie within 30 m of three independent survey contacts. EB5 and EB6 both
face Little Honker Bay. No strong contacts linked them through the
vegetation classification. Existing hydraulic tests are known. No
lidar values from this survey have yet been requested or seen.

## Independent check on levee continuity

Use the five DWR crossings and pre-project levee directions visible on
[page 11](https://neet.ecoatlas.org/upfiles/6548/Bradmoor%20and%20Arnold%20Monitoring%20Plan_AMMP_BradArnold_January2021.pdf#page=11)
of the design. Approximate the centerline tangent by the endpoints in
unscaled image pixels below. The coordinates run from left to right.
The interior is to the south for the northern pair and to the north
for the other three.

| Cut | Left endpoint | Right endpoint |
|---|---|---|
| EB1 | 584,99 | 627,31 |
| EB2 | 720,122 | 814,196 |
| EB5 | 936,772 | 1009,780 |
| EB6 | 723,897 | 808,782 |
| EB8 | 346,865 | 461,925 |

Use the saved transform. Export a local patch of the original surface
around each crossing, retaining units, datum, grid extent, flags, counts
and checksums. Do not fill missing terrain or shift the design to fit.
Use a 1 m analysis grid on the straightened levee with a 200 m
half-length and a 120 m cross-shore radius. Inspect the relief, the
maximum reported surface along parallel crossing paths extending 40 m
each side of the plan crest, and the width below +0.5, +1.0 and +1.5 m
NAVD88. Check a 25 and 55 m extension and a three-cell median as
sensitivity. A low crossing is evidence for a possible opening, subject
to a high neighboring levee on both sides. Use the 1.5 m case as primary.

Call a supported surface gap only if a continuous low crossing lies at
least partly within 60 m alongshore of the design center, spans at least
10 m, is bracketed by ground at least 0.5 m higher on both flanks, and
persists at a different cross-shore length. Report widths against the
permitted 130–230 feet. Distinguish ground width, crossing interval,
possible submerged opening and surveyed throat. Compare with the adjacent
parallel control locations 100 m either side. Report missing or
inconclusive checks explicitly.

If the perpendicular crossing is inconclusive, check a turning low path
across the same 80 m band with four-neighbor connectivity. Require a
durable path with 5 m erosion and recheck at 3 m. Limit the search to
60 m alongshore either side of the original center. Also test whether
the center of the 2024 tidal class, within one 60 m grid cell, reaches
low ground on both sides. These are weaker exploratory checks. A dry or
blocked passage cannot be inferred solely from a failed test. Neither
check changes the primary screen. No adoption, exact breach area,
connectivity claim or stage-dependent hydraulic rule follows from this
topographic study alone. Any hydraulic follow-up requires a new plan.
