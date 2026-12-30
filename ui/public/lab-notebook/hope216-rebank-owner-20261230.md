# Does an extra land test cut wet area from the modeled seam?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-owner-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Checking coarse membership a second time drops some water already represented in the fine grid.

## Question

Can a fine terrain sample be charged to mapped storage but disappear in the optical comparison because of inconsistent spatial ownership?

## Method

Use only the existing 1986 case, registered mapped head and volume, fixed and area-derived proxy and both target halves. Verify that every candidate point in the fine depth ledger belongs to at most one of the original core and mapped margin. Confirm that each cell center agrees with the coordinate lookup. Preserve barriers, terrain thresholds, canal exclusions, legal domain and all underlying head computations.

First reconstruct the exact legacy classifier for the nine points in the central 30 m target and for the four half-pixel moves. Count samples which are wet under the owning elevation cell but rejected because the subpoint falls outside its center owner. Check the converse. Compare a single-owner rule using that same ledger over the entire fine rectangle. Preserve the original camera pose. Compare both optical projections before any rounding and distinguish projected area from volume.

Retain the common prior dry and target support and the same core, margin, distant and aggregate losses. Require identical controls away from the boundary, no loss in either error type for adoption and improved total and squared errors at both April targets under both rates. Keep movement into unsupported land explicit. This is a technical check on offline observation policy with no operation changes.

## Measured

Count removed and added wet points before scoring. Report fractional area and both kinds of binary error. A centroid convention cannot independently settle physical ownership at a surveyed boundary.

## Results

The legacy sampler rejected 358 to 595 otherwise wet subsamples on 6 April across the two rates and halves. It rejected 216 to 225 on 22 April. These are repeated point tests at the center and displaced footprints. They are not independent cells.

For a central footprint, one assignment changed one to four binary decisions per April realization. Fixed-loss errors fell from 959 to 957 and 1,350 to 1,349. Prior-loss errors fell from 4,849 to 4,848 and 1,665 to 1,664.

The prior-loss squared error increased on the first date. The symmetric binary count did not change on that comparison. The method failed the full test.

## Physics

The older operator rechecks coarse membership at optical subsamples. Fine-cell and coarse membership can differ near the join. The accounting choice is real but small relative to the earlier water-loss discrepancy.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use single assignment as a diagnostic control for conservative geometric overlap. Keep the earlier benchmark and release settings unchanged.

## Limitations

The observed mask is a coarse categorical class. The fine rectangular cell extends across the represented boundary where only part of it is genuinely wet. The storage ledger uses a planar area approximation.

An assigned angular rectangle can extend partly beyond a coarse boundary. Accounting consistency cannot prove the true location of a narrow physical bank.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:19:48.455920+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-owner-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-owner-20261230.json)
