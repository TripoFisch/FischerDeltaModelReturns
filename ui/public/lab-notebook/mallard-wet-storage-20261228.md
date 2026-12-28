# Can the tide leave water and salt on the marsh and return them later?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-wet-storage-20261228.html) · Delta salinity · 2026-12-28 · completed

Adding connected bank water helped both marsh gauges in one run and hurt both in the other.

## Question

How much connected marsh is available at the two Mallard branches and does filling and draining it help both salinity gauges?

## Method

Seek finer public topography. Determine usable resolution, datum and flooding connectivity around 489 and 490. Mask levees and unrelated water. Combine uncertainty in terrain level with actual model tide. Try explicitly filling and draining conservative bank storage within the existing water accounting. Keep throughflow unchanged. Avoid double counting wet volume. Compare to neutral storage and the reserve-only repaired solver. Document limitations if surveyed channel bathymetry or datum transformation is missing.

## Measured

Compare all matched gauges, both November starts, days three to five and the full lead bands, versus hold and 25-hour mean. Require lower full-window error at both marsh gauges on both starts and no other station over 1 percent worse. Keep tracer error below 1 ppm, verify nonnegative inventories, wet/dry reversibility, no duplicated storage and the original water balance. No promotion without verified bank geometry, tidal connection and datum.

## Results

Combined 2 m bathymetry and 1 m bank elevations cover 90% and 96% of the two corridors. At +2 m the connected banks span 25,036 and 54,616 square meters.

First Mallard error moved from 1.126 to 1.129 and from 1.092 to 1.087. Second Mallard moved from 1.614 to 1.615 and from 1.607 to 1.603 in practical salinity.

On days three to five, Second improved by 0.004 and 0.005. First changed in opposite directions. Both terrain shifts and the state grid alone also failed the full-window rule.

## Physics

Connected ground grows sharply with tide. The bank can hold and return salt while preserving the original volume.

## Prediction

Both gauges lost to holding the last reading on both starts. The full-window criterion failed.

## Decision

Keep the original forecast. Obtain local water levels and drainage times before coupling marsh storage. Nothing was deployed.

## Limitations

Lidar water is flat. Only bank elevations above 0.5 m contribute. The reach-average curve omits lateral travel time and unverified openings.

Use the locally repaired historical baseline and the verified matched station arrays from bay_tidal_flux_20261228. September 3, October 3, November 2, 2026 336 h runs use observed future boundary conditions. November 19 is sparse and ends at 332 h. For marsh use only both November reserve cases. Require identical control water and starts before changing anything. Use no future sensor data to choose a parameter or update the state. No matched DSM2 salt forecasts. Preserve protected holdouts and live settings.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_fork_pressure_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Keep the original forecast. Obtain local water levels and drainage times before coupling marsh storage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-wet-storage-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-wet-storage-20261228.json)
