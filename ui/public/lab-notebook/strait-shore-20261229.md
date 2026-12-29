# Are forecast points connected to the same water as the gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-shore-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

One named model station and its gauge at Alameda sit on different sides of a mapped dry strip.

## Question

Which gauges and model cells share mapped open water, and which flats could fill and drain near a tide station?

## Method

Inspect a NASA San Pablo Bay satellite image for the strait, shoals and branch mouths. Compute local shoreline support from the registered Bay display water footprint, the state shoreline atlas and the mapped 3DEP tidal storage table. Use WGS84 to UTM zone 10N. Keep every original location. Check station metadata for NOAA’s current meters and tide gauges against named forecast cells and the mapped shore. Use only geographic coordinates in the first archived forecast file. Record the nearest mapped wet support at each point and the fraction of the straight segment crossing dry mapped space.

For the hydrographic comparison use explicitly named water stations within 500 m of that meter and show the stricter subset with a fully wet connecting segment separately. Half a kilometre matches the region’s marsh mouth radius, not an assurance of equal water level. Never treat straight-line distance or a common place name as a current-depth match.

## Measured

Retain station latitudes and longitudes, displacement and dry-path counts, high and low water storage volumes per contributing gauge and published datum comparison. Stop before making skill claims. If an offset differs from the regional datum by more than 1 cm, report it and withhold that station’s storage operator.

## Results

About 144 m of the straight segment at Alameda falls on mapped dry space. Repeating the December comparison without that pair leaves three station wins out of six.

The San Pablo and Suisun expansions are visible on an archival satellite image. Gauge coordinates and shoreline polygons alone cannot establish the volumes of channels or flats.

## Physics

Mapped line crossings can include piers and differences in shoreline resolution. A straight segment provides a warning but cannot prove hydraulic disconnection.

## Prediction

Pairing by station name alone can give a misleading interpretation. Preserve both the entire set and the subset whose connecting segments stay wet.

## Decision

Keep the sensitivity panel and original coordinates. No station has been moved.

## Limitations

Display outlines are geographic context. They cannot certify channel depth at a float, a wet/dry transition, or acoustic beam range.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the sensitivity panel and original coordinates. No station has been moved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-shore-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-shore-20261229.json)
