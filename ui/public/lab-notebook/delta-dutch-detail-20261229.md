# Can a second elevation product resolve the missing Dutch Slough terrain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-detail-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A later California survey covers the restored parcels where the national terrain products leave a gap in dates or footprint.

## Question

The 10 m state grid lacks most interior elevations. Which dates and map products actually cover these openings?

## Method

Inspect the public National Map 1 m DEM and lidar coverage at the independently mapped 2022 parcels. Cross-check collection dates from source metadata, elevation datum, footprint and overlap with the 10 m grid. Compare barrier and terrain samples in the previous masks when a dated product is available. Keep acquisitions before the November 2021 restoration separate. Also check independent state and coastal terrain or as-built records as alternatives.

## Measured

Require valid terrain or as-built survey support for a fitted bed elevation or opening, georeferenced evidence that postdates restoration and checks against both aerial images. Do not fill unknown marsh floor from the gauge target. Diagnostic scenarios can only use explicit bounds.

## Results

The local Contra Costa coverage is older than the breaches. The newer Sacramento catalogue entry does not supply the needed parcel coverage.

The two DWR windows supply 2,394,300 and 2,941,200 valid samples. The state surface uses elevations in feet and the NAVD88 datum.

## Physics

The 2025 hydroflattened surface supports a test of floodplain connectivity above the mapped water level. It cannot reveal depths below that surface.

## Prediction

The survey is an independent geometry constraint only.

## Decision

Use the post-restoration survey for floodable land and retain explicit uncertainty about permanently wet channels.

## Limitations

Hydroflattened water pixels are not a bathymetric survey. The service year describes a product, not the acquisition time of every return.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-detail-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-detail-20261229.json)
