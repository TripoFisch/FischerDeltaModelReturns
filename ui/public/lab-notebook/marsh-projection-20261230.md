# Can the browser preserve the satellite mask at its boundary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-projection-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A one-metre inward margin on the artificial sample envelope resolved the coordinate mismatch. The browser now supports exactly 1,900 more Delta pool seeds.

## Question

Can metric and browser coordinates agree on all admitted seed positions after reprojection?

## Method

Rebuild the same six water polygons. Move only the clipping limit of the sample hull one metre inward in projected coordinates. Preserve the satellite water threshold, twenty-metre pixel margin, all original map features and all actual seed positions.

Check the exact newly admitted indices in the browser, then repeat static samples in all nine maps and both walks on the final map. Verify any new blocked crossing.

## Measured

Compare against the first export for integration errors, the original map for net coverage and the previously inspected 2026 dates for retained agreement.

## Results

All 10,062 Delta pool seed indices agreed across representations. Liberty added 1,081 supported seeds with 4,310 water classifications among 4,316 observed pairs. McCormack-Williamson added 819 with 3,046 of 3,104. The classification rules still passed. Neither tract was extrapolated to its banks.

The Delta retained 4,052 unsupported starts. New Hope accounted for 3,008, West of Snodgrass 67, Liberty 332, McCormack-Williamson 642, Discovery Bay two and Franks Tract one. Keep the conditional floodplain cells separate from permanent water.

Among the 6,010 supported Delta walkers, the guard prevented all dry endpoints in 360,600 steps and none froze. Channel 400 fractions 0.415 and 0.445 had line-only alternatives inside the new water polygon but separated from the model centre by its edge. Both were declined. All other regions kept their earlier results.

## Physics

The clipping hull of sampled locations is not a surveyed bank. A point exactly on its boundary has an ambiguous classification when converted between projections.

## Prediction

A display reconstruction does not measure forecast skill.

## Decision

Keep the conservative map locally for display only. No change to solver geometry, storage, releases, particle coordinates or production.

## Limitations

This margin only avoids a coordinate ambiguity. The imagery and dates were already examined. It is not a new validation set. The July shortfall in McCormack-Williamson remains. These polygons identify repeated observed water, not a current inundation boundary.

## Reproduction

Use the hull option and compare the candidate file byte for byte with the regional display water. Check indices with check_indices.mjs and compare the paired movement and channel receipts.

## Record history

- 2026-12-30 · Registered after the original holdout and first conversion. This is a numerical integration test, with no new independent holdout.
- 2026-12-30 · Keep the conservative map locally for display only. No change to solver geometry, storage, releases, particle coordinates or production.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-projection-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-projection-20261230.json)
