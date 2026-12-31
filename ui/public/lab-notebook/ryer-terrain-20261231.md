# How deep is the actual waterway above Shag Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ryer-terrain-20261231.html) · Forecast scoring · 2026-12-31 · completed

The terrain supports an open stair-step route at every tide checked, but the adjacent Liberty Cut section used as a proxy carries too much water for its depth.

## Question

Does the independent terrain support the photographed route, its donor cross section and its resistance?

## Method

Trace the 2016 orthophoto route on the already archived March 2025 DWR 10 m Bay–Delta elevation grid, version 4.3. Check the route at five published NAVD88 tide elevations with four- and eight-neighbor connections.

Resolve cross sections every 50 m, excluding corners and endpoints. Compare wetted area, depth and integrated Manning friction at unchanged roughness. Perturb bank and axis placement by one grid cell.

## Measured

Width, depth, wet area and perimeter. Manning resistance per squared flow integrated along the surveyed route, connection status and missing data at five fixed tidal elevations.

## Results

The DWR grid preserves a continuous route even at mean lower low water. All 324 missing terrain cells were outside the test corridor. One eligible transect crossed the 200 m half-width limit and 63 were resolved.

At mean tide the median resolved width is 50 m and median section-average depth is 2.94 m. The borrowed profile is 60 m wide and 4.94 m deep on average. Mean measured flow area is 160 m² against 297 m² assumed.

Integrating resistance instead of using average geometry gave 12.09 times the proxy friction per squared discharge at mean tide. Adding one bank pixel on each side reduced this ratio to 8.27. Removing one on each side raised it to 27.87. At the five primary tide references it ranged from 9.57 to 20.84.

## Physics

Independent topography confirms the channel and suggests substantially lower conveyance. Narrow shallows contribute disproportionately to friction. This is additional to any losses at bends.

## Prediction

No station or forecast results were used. The terrain cannot establish the exchange rate without bathymetric and roughness checks.

## Decision

Test distributed sections and one resistance-equivalent section as separate controls. Keep both private until hydraulic, timing and regional checks pass.

## Limitations

The original terrain read stopped at missing cells. Explicit masking and a count confirmed all missing cells lie outside the 100 m corridor. No missing cells were assigned elevations.

A 10 m grid only spans about five pixels at the median section. Some DEM cells are interpolated and the 2025 edition incorporates older surveys. Gross volume and friction from available sections omit unresolved cuts and are screening estimates.

## Reproduction

Use the exact DEM zip listed in source.json, the prior ryer-storage source modules and the prospect-reference archive. Run stair_terrain.py ARCHIVE_BASE DEM_ZIP NEW_OUTPUT. Verify the copied tables with verify_terrain.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Test distributed sections and one resistance-equivalent section as separate controls. Keep both private until hydraulic, timing and regional checks pass.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ryer-terrain-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ryer-terrain-20261231.json)
