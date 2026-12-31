# Does the old Liberty storage table already include Little Holland?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/little-holland-20261231.html) · Forecast scoring · 2026-12-31 · completed

Little Holland can account for about two fifths of the unassigned mean-tide area near Liberty Island. The older model documentation treats them separately, so this geometric match cannot establish historic ownership.

## Question

Can the apparently excess storage near Liberty Island be explained by an adjacent tidal basin without duplicating an existing channel or pool?

## Method

Fix an independent interior boundary from two registered California wildlife orthophotos and locate the two documented openings. Check DWR 10 m terrain against the historical USGS 1 m bathymetric grid. Count continuously connected cells at five local tidal levels and repeat with edge changes and diagonal access.

Inspect every archive pool and adjacent channel. Exclude already represented footprints, including a conservative corridor at the widest local channel section. Report signed discrepancies against the complete original Liberty storage table and integrate them over the sampled tide range.

## Measured

Interior surface, connected and isolated water, channel and pool overlap, static opening sections, signed area and tidal volume discrepancies and their sensitivity to geographic assumptions.

## Results

At mean tide 2.350 km² is connected through both Little Holland openings. The original native curve exceeds the Liberty-only estimate by 5.749 km². Including connected Little Holland leaves 3.399 km² unexplained. Absolute mismatches improve at all five levels. The integrated difference drops from 6.743 to 3.791 million m³ after the channel exclusion.

None of the 3,109 pool or flooded-cell records shows mapped interior overlap. The closest other connection is 493 m away. No mapped channel corridor covers a connected interior cell at mean tide. At the highest reference tide the conservative exclusion removes 200 m². Hydraulic attribution remains uncertain for neighboring channels.

Within the same interior the old survey reports 2.742 km² below mean tide and DWR gives 2.394 km². Their mean absolute bed difference is 0.212 m. The 10 m cross sections near the two catalog positions suggest 120 m² at the north entrance and 522 m² at the southern opening, with substantial resolution uncertainty.

## Physics

Both openings have a continuous path to the same interior at mean tide. Greater southern access is consistent with the agency survey. The original nominal reservoir was explicitly described as Liberty Island, and its exchange historically reflected downstream tidal changes. Similar total area does not demonstrate that a distinct existing basin is missing from every hydraulic term.

## Prediction

No river time series were used. Integrated error here describes a geometric difference in capacity between two tidal levels, not a measured exchange per tide.

## Decision

Register separate storage and routing tests under the original area curve. Do not add the entire tract, duplicate channel water or use the historical scenario coefficients in operations.

## Limitations

The interior trace excludes the main perimeter channels, differs from the full administrative footprint and is smaller than the public elevation survey extent. The survey and DWR grid can share data. A fine pixel does not resolve uncertainty between sounding tracks.

The overlap check uses mapped widths, node connections and reservoir outlines where available. Reach storage or calibrated connection coefficients could already account for parts of the response. Estimated opening sections at sensor coordinates are not engineered clear widths.

## Reproduction

Recreate both registered orthophotos, 10 m terrain, USGS raster and original area table using sources.md. Run tract_store.py then verify_tract.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Register separate storage and routing tests under the original area curve. Do not add the entire tract, duplicate channel water or use the historical scenario coefficients in operations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/little-holland-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/little-holland-20261231.json)
