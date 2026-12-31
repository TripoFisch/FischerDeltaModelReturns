# Is a constant-width northern waterway a reasonable approximation?

The first network geometry uses a CDFW plan-view width and the nearest native bed profile. Before seeing the station scores, check the mapped route against independent ground elevation data. This is a static geometry audit only. No new observations, no station outcomes, no replays or sealed starts. It cannot establish the date or final shape of a restoration opening.

## Sources and extent

Use the already archived California DWR Bay–Delta 10 m grid dated March 12, 2025. Require the prior delta-turner-maps SHA256 6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a and retain projection, unit and source provenance. Compare the existing CDFW 2016 aerial polyline from ryer-storage and both meter points. Consult [USGS 1 m Cache Slough terrain metadata](https://cmgds.marine.usgs.gov/catalog/pcmsc/DataReleases/ScienceBase/DR_P9AQSRVH/DEM_CacheSloughComplex_2020_NAVD88_u83_meters_metadata.faq.html) to assess source vintage or gaps. No downloading an unrelated flood record or large unverified terrain files. Report datum ambiguity if the correct level cannot be established.

## Geometry checks

Use the five local tidal reference elevations from the Liberty Island plan, the same static native profiles and prior 3,737 m polyline. Sample the full cross section around the centerline at 50 m intervals, excluding one visible width at each right-angle turn and at each end for the main statistics. Resolve bank-to-bank water width, flow area, maximum depth and width-weighted mean depth from 10 m cells, taking the connected wet interval that contains the mapped axis or the nearest wet pixel within one cell. Limit each half-section to 200 m and report intersections that run out of bounds. Report open or unresolved transects. Count the wetted pathways around the turns as a connectivity check, using both edge-only and diagonal connectivity, a mask within 100 m of the mapped axis and the same five datum levels. Any shortcut or pixel ambiguity warrants new survey or a finer grid, not assigning a guessed invert.

Compare area, width, gross wetted volume and integrated friction per unit discharge squared against the donor Liberty Cut section at the same roughness. Average the Manning resistance over the actual resolved sections rather than constructing an average cross section and assuming its resistance is representative. Check sensitivity to an entire-cell lateral displacement and to a pixel at either bank. Avoid treating isolated ponds, 2016 imagery or static cells in old topography as proof of present flow.

## Decision

If the complete path appears on the 10 m DEM at least at mean tide, estimate a predeclared equivalent section or several sections for a separate numerical trial. If unresolvable, record the specific breaks and do not derive a production channel. Give the direction and magnitude of geometry uncertainty even if the hydrologic trial subsequently fails. No change to the model or earlier registration.
