# Does the Steamboat meter see the same water as the numerical reach?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/steamboat-mapping-20261231.html) · Forecast scoring · 2026-12-31 · completed

Three agency catalogs place the Steamboat meter roughly 800 metres downstream of the point previously scored. The Sutter positions are upstream of their old midpoint and agree less well. Recheck station placement before altering the water equations.

## Question

Could a station location, channel section, reference level or omitted route help explain the persistent Steamboat timing loss?

## Method

Cross-check each CDEC event-flow code, current operator, historical USGS identifier, location precision and vertical reference. Use the same projected map frame for the agency coordinates, channel geometry, a separately traced 2016 aerial line and the 10 m DWR elevation grid. Keep physical and hydraulic chainage separate.

Compute 80 integrated section comparisons over five NAVD88 levels, two channels and eight placement or width choices. Retain rejected cuts and known junction ambiguity. Compare the historical single-beam survey with occupied terrain cells under the documented unit convention and the alternative interpretation.

The first 200 m point queries encountered a service transfer limit or timeout. The retained secondary check uses bounded 50 m queries at the two USGS positions. Collect all returned pages and check the final transfer status.

## Measured

Agency chainage, distance from the channel axis and midpoint, elevations, geometric area, cross-sectional coverage and hydraulic resistance at five fixed reference levels. No water records were used.

## Results

The state, federal and operator coordinates place the Steamboat monitoring section at 70.8–71.5% of channel 383, 806–829 m downstream of the geographic midpoint. The operator point implies an 816 m shift on the 3,803 m hydraulic length. Its independent aerial location gives 71.3%. The mapped reach runs from node 340 to 303.

Sutter’s state position is at 23.7% of channel 379. The federal and current operator positions are at 41.0% and 40.1%. The disagreement is up to 167 m along the mapped reach. At the 1.5 m reference surface, the state point is just beyond the smoothly connected wet transect, while the operator position is inside. The reach from node 339 to 300 measures 966 m on the map and 857 m hydraulically.

At 1.5 m NAVD88, 38 of 39 primary Steamboat cuts were resolved. Mean wetted area was 251.8 m² versus 249.9 in the hydraulic grid. The resulting resistance ratio was 1.08. A one-cell change to the width assumption took that ratio below and above one. The first Sutter cut was unresolved. The alternate aerial tangent intersects a 610 m wet span at the junction, inconsistent with treating the whole span as isolated Sutter water.

The historical state survey returned 404 soundings in 32 raster cells at Steamboat and 2,367 in 52 cells at Sutter. With the documented foot conversion, mean absolute differences were 1.31 and 2.35 m. The alternative metre reading gave 1.72 and 1.45 m, a contradictory ranking. These old points cannot independently establish either current bed.

## Physics

Both legacy federal records give zero feet NAVD88. Sutter’s pre-2005 adjustment does not apply to 2026. Today's Steamboat catalog lists a site elevation without a verified current gauge zero. The archive and terrain share NAVD88. A bank coordinate can refer to the recorder rather than the velocity sampling section. No separately verified barrier was found between these positions and the old midpoint.

## Prediction

Station alignment is a plausible source of conflicting phase results. The static geometry gives no measured forecast accuracy and does not establish that a changed position improves agreement.

## Decision

Apply identical station projections to all four archived trajectories, retaining their exact midpoint controls. Keep raw stage offsets separate. Do not change bed levels, roughness or datum from this screen.

## Limitations

The plan lines and old bathymetry have finite positioning accuracy and can share measurements with the DWR terrain. The first section near each fork is particularly sensitive to which adjacent branch is included.

Reclamation now operates both flow stations. Its published coordinates are rounded. The operator handoff alone says nothing about relocation, calibration or a changed cross section. A current instrument survey would take precedence.

## Reproduction

Follow sources.md to recreate the two position inventories, historical terrain subsets and image checks. Run branch_maps.py and verify_maps.py with the previously registered geometric archives.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Apply identical station projections to all four archived trajectories, retaining their exact midpoint controls. Keep raw stage offsets separate. Do not change bed levels, roughness or datum from this screen.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/steamboat-mapping-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/steamboat-mapping-20261231.json)
