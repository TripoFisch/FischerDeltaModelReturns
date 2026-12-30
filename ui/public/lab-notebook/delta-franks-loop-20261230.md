# How much water can bypass the Franks Tract junction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-loop-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A mapped bypass lets water return to channel 264. About 7% of its simulated supply came from that same channel. The imposed flows need much more pressure than the original channel gradients imply. The projected routing barely improves Holland and loses to our earlier test.

## Question

Can a finite loop explain direct plume transfer better than a single junction, while preserving the water and sediment budgets?

## Method

Use only the three open autumn replays. Build a loop with separate finite passages around the strip, a shallow 268 entrance and the same solved port water. Test friction, inertia and source-tag transport against a closed bypass and an exact mixed control.

Give each surveyed wet cell to one passage. Estimate series resistance from the measured depth and available width. Repeat with half the search width.

Solve a three-arm momentum balance around the strip at every five-minute interval. Compare closed and open bypass, inertia and equilibrium, and one or four mixed cells per path against zero residence.

Track each source separately through both flow directions. Test whether the required pressure differences are compatible with the parent model. In a separate replay, use source preferences for equal-volume swaps only, without adding any storage to the original Delta model.

## Measured

Use all 17,745 matched quarter-hour optical readings from October 18, November 2 and November 19, 2026. Compare with the original model, the previous depth-weighted route and holding the last Holland reading.

Require lower absolute, root mean square and centered squared errors at Holland on each date. Require both five-site averages to fall for each week and overall, and both averages to fall at the other four sites combined. Veto any station-period loss above one percent.

## Results

Local flow closes within 4e-14 cubic metres per second. The bypass carries 30 to 31 million cubic metres toward 265 and 26 to 29.4 million back in each replay.

The simulated share returning to 264 is 6.90 to 7.73% with storage, 3.34 to 3.73% with the bypass closed and zero with instantaneous mixing.

All open variants clear the original scoring screen. None clears it against the earlier depth-weighted directions. The pressure discrepancy rules out adopting the split.

## Physics

Mass balances close, but pushing the original discharge through the shallow 268 section requires a head difference of 64 to 92 cm at the 95th percentile. A linear share of the parent channel gradient gives only about half a centimetre.

## Prediction

The five-site average RMSE moves from 6.26136 to 6.26087 estimated mg/L. The earlier depth-based routing reaches 6.26043. Every treatment still loses at Holland to holding the last reading.

## Decision

Keep the existing solver. First resolve the channel cross sections and drive the isolated loop with boundary water levels so that each discharge can respond to the losses.

## Limitations

The local calculation uses simulated port water, a fixed water surface for the terrain estimate and an assumed width. The imposed discharge cannot respond to head losses at the shallow entrance.

The full Delta test projects route preferences onto current water. It does not delay actual sediment or change the solved geometry. A true loop would need a joint hydraulic solution and an explicit division of existing storage.

These development replays use revised inputs. Suspended sediment is estimated from turbidity. No instrument here verifies the internal split or the return share.

## Reproduction

Follow the replication section of the linked study. It includes the three open dates, control replays, terrain extraction, scoring and nine checks.

## Record history

- 2026-12-30 · Registered the mapped loop, continuity, uncertainty runs, conservative projection and scoring rules before deriving the new geometry or comparisons.
- 2026-12-30 · The nearest grid point of the ring did not directly touch the earlier entrance path. Used a continuous 1 m wet connector and verified both sides of every diagonal.
- 2026-12-30 · Before evaluating pressure, registered a check against solved stage gradients as well as the tag, continuity and sediment comparisons.
- 2026-12-30 · Completed the isolated loop and whole-network comparisons and retained all failures. No settings or release changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-loop-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-loop-20261230.json)
