# Do the three largest shoreline conflicts resemble open water in aerial imagery?

At the two largest connected omissions and the largest model-only patch, does independently acquired aerial imagery support an open channel, a broad pond, or a vegetated surface?

## Design

Retain the connected-area ranking from channels.json on the full survey. Use one square 3,600 m wide around the point-on-surface of the two largest connected mapped-water omissions and the largest connected model-only patch. Obtain bounded 1,200-pixel 2022 USDA NAIP four-band images through California Fish and Wildlife. Request the acquisition-day index at each window and retain all dates. No alternative years, extra views or shifted windows. Retain failed requests and unavailable support.

Keep raw tiles and views private. Save service links, exact projected bounds, attribution, acquisition information, hash and validation status. Require a 32610 georeference, 3 m sample spacing, 1,200 by 1,200 pixels and RGB plus near-infrared, with resolvable variance and over 95% valid pixels. Inspect true colour with both coastlines. Use the ratio of green minus near-infrared brightness to their sum as a qualitative water indicator. For indexed pixels report fractions greater than −0.1, 0 and +0.1 separately. Never convert brightness into stage, depth, current, flux or salinity.

Use polygon intersections projected on the same raster. For every disagreement compare nearby agreement on water and on land. Also exclude a 15 m strip adjacent to either edge to test alignment. A compact water polygon can still be a facility pond behind an embankment. Check for linear barriers in the image, and keep a partially visible connection unresolved.

## Evidence and decision

The local positive-index fraction must be higher for jointly wet pixels than jointly dry ones by at least 15 percentage points at zero threshold to interpret a window. Require at least 500 valid pixels in the comparison class after excluding edges. Only call one side more water-like when its proximity to the reference classes persists across all three thresholds and after excluding edges. Report conflicts and unavailable calendars as such.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. Exception limited to six new public requests, three named NAIP tiles and their date indexes, using TLS and the declared byte bounds. These observations provide visual geography only. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

Aerial mosaics are acquired on different days. Image brightness ratios vary with vegetation, sediment and reflection. Aerial appearance alone does not authorize changing the physical shoreline.
