# Do the Bay currents follow the selected Delta forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bay-coupling-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The two Delta solvers sent different water to the Bay, but both maps showed the same Bay currents. Passing the flow change through each crossing reduced the mismatch at all 25 outlets in this frozen forecast.

## Question

When Delta flow differs between the two models, does the water entering the Bay change too?

## Method

Compare the two editions of the 31 December 2026 01:15 UTC issue. Identify every channel by its physical endpoints and the position and direction of its cut. Match the actual hourly Bay samples to the quarter-hour network forecasts without extrapolating.

Project only the difference between solvers onto the wet Bay mesh. Preserve the reference tide and water levels. Test one total adjustment against individual channels and test six 15 km coastal sections against the 66 paired edges. Require zero change when both networks provide identical water.

Compare the usual midpoint rule for flow with the exact integral for linearly changing depth and velocity along each edge. Check shoreline leakage, the speed of disturbances, layer shear, the ocean outlet and mass transfer of a passive tracer.

Read the changed forecasts back through independent decoders. Rehearse 14 days with and without the new option, leaving all previously recorded predictions intact. Protect every stored sample through creation. The final public forecast sample can require the next hourly field for interpolation.

## Measured

Root mean square flow differences in cubic metres per second (m³/s). A smaller number means the mesh better represents water arriving from its own channel network. The reference is a second model in this test.

The correction covered 336 hourly fields from 03:00 UTC on 31 December to 02:00 UTC on 14 January. The interval between the first and last is 335 hours. The Bay had surface and bed current views for 21 of those hours and the coast for all 336.

## Results

The original Bay fields agreed more closely with DSM2 at all 25 crossings. Against Sturgeon, the combined flow error at the boundary fell from 36.19 to 1.93 m³/s. Across individual outlets it fell from 4.221 to 0.261 m³/s. A single adjustment to the total left 3.188 m³/s. Matching each channel helped all 25.

Using linear changes in water depth and velocity along each edge gave a smaller relative gain. Combined error fell from 140.72 to 134.84 m³/s. Per outlet it fell from 19.05 to 18.41 m³/s. The added flow alone missed the intended change by 0.050 m³/s per outlet under this calculation. Much of the absolute mismatch was already present in the shared mesh.

Applying six large coastal adjustments left 0.254 m³/s of mismatch per edge in the added flow before encoding. Transferring each edge separately reduced that to less than 0.000001 m³/s. After encoding, the mismatch per edge was 0.000139 m³/s. The original coastal circulation can still have large local differences.

Encoding every velocity in its original 16-bit range would have overflowed 30 bulk columns and 9 view columns. A float32 velocity carrier preserves the smaller differences. Rounding to the nearest value at the open ocean left a peak net residual of 0.06855 m³/s. Carefully choosing between the two adjacent float32 values at 1,108 open-boundary components reduced this to 0.000112 m³/s.

The maximum added Bay speed was 0.0196 m/s. There were no changes at dry nodes or new crossings of critical flow. The additional shoreline flow on any single edge was below 0.0008 m³/s after decoding. The difference between surface and bed currents changed by less than 0.000000060 m/s.

Four one-kilogram tracer releases crossed into the next mesh. Three started near Delta outlets and one near the coast. No mass was lost at a join in either run. The largest mass balance error over 24 checks was below 0.000000000005 kg.

Between hourly anchors the quarter-hour flow changes still differed by 0.502 m³/s per crossing. Over 335 hours the signed integral differed by about 108,000 m³. The absolute network change integrated across all outlets was 28.74 million m³.

All 2,230 files matched the control when the option was off. When enabled, only the two version catalogs and 46 current files changed. Previously stored rows within those files retained all 476,312 decoded velocity values outside the test window. The original station and supplemental hourly prediction arrays matched in every run.

## Physics

The tested network exchange closes under the midpoint discharge rule. The linear depth integral, subhour timing and unchanged scalar fields limit how far that result applies.

## Prediction

No gain against measured water, current or water quality was established. The issued forecasts used for scoring remain unchanged.

## Decision

Keep the current correction as an explicit publishing option. Keep the default path unchanged until separate review. No older issue is rewritten.

## Limitations

This fixes one-way water transfer, with the same velocity increment at every existing depth. The sea does not push a new pressure signal back into the channel network. It does not establish conservation in every cell or at every instant.

Salt and temperature remained fixed. The same concentrations passing through a different current change their transported amounts. The scalar diagnostics in the evidence use midpoint concentrations and do not close the salt or heat budget.

No later measured record qualified for an independent test. Before interpreting an improvement in boundary consistency as a gain in forecast accuracy, test a newly issued alternative against later measurements.

## Reproduction

The reproduction guide lists commands for the archived 20261231T0115Z issue with the original and Sturgeon versions. It requires the preserved forecast files. No historical forecast was replaced.

The first diagnostic used a 5 km grouping instead of the declared 15 km. Keep that earlier result separate. The first comparison also assumed ISO and compact cycle strings would match literally. The final audit compares their represented UTC instants.

The view check initially assumed every day had both layers. It now uses only declared days. The stage check initially expected identical index files after publication. It now checks the expected metadata receipt separately and requires every field file to remain unchanged.

## Record history

- 2026-12-31 · Registered at 2026-12-31T07:40:00+00:00 before sampling the forecasts.
- 2026-12-31 · Registered forward correction at 2026-12-31T07:44:27+00:00. Fetched coastal geometry had a different segment width than the generic diagnostic.
- 2026-12-31 · Registered the mixed carrier and publication guards at 2026-12-31T07:50:48+00:00.
- 2026-12-31 · Registered at 2026-12-31T07:55:05+00:00. Bound final rounding error at the open ocean
- 2026-12-31 · Registered at 2026-12-31T08:10:01+00:00. Subhour timing and passive tracer crossings
- 2026-12-31 · Registered endpoint and civil-clock safeguards at 2026-12-31T08:14:56+00:00.
- 2026-12-31 · Completed the controlled replay. Individual crossings and paired coastal edges were retained for optional use. Forecast skill remains unevaluated.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bay-coupling-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bay-coupling-20261231.json)
