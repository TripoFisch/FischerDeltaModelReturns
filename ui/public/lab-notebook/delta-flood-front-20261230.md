# Can two earlier satellite views predict the next flood edge at New Hope?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-front-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Two earlier views reproduced much of the April flood retreat, but the March estimate missed the increase in water loss. A separate partial satellite view gave hundreds of conflicting water labels. Of 509 archived misses on the common area, 477 fell where optical methods disagreed.

## Question

Does a recession law driven by the actual changing shoreline, flooded area or removal capacity better reproduce later mapped water, using only earlier images to infer loss?

## Method

Rebuild corrected wet masks from verified public Landsat scenes and 3DEP terrain. Infer equivalent water levels from two earlier views on alternating roughly kilometre-scale tiles. Score each later view on the opposite tiles. Swap training and test groups. Require paired usable inputs and record all coverage limits.

Compare holding the last observed picture and stage, extrapolating the net volume and stage change, and transferring a prior island removal scale. Test a changing wet perimeter loss law using exact terrain breakpoints. Include controls on analysis resolution and definitions of visible water. No fitted pump, hindcast operation or native update.

After observing a mismatch in the partial March image, compare two quality masks and count temporary dry sequences at matched cells with and without additional cloud clearance.

After those masks disagreed, check green and shortwave infrared reflectance at three fixed cutoffs. Locate earlier errors relative to areas of agreement and disagreement without recomputing levels or replacing any measured marks.

## Measured

Count missed and falsely marked wet cells, intersection over union, wet-cell timing and support. Check clipping at zero available water, exact volume accounting and shoreline length against direct wet raster perimeters. Separate partial photos, strict labels and near-dry periods.

## Results

With only 14 and 21 March available, carrying the prior net removal forward to 6 April missed 459 of 2,755 cells. Holding the picture missed 525. Starting from 21 March and 6 April, constant removal missed 172 of 3,024 on 22 April versus 1,261 for holding the picture. The inferred net loss across the two training halves rose from 0.13–2.41 m³/s to 8.46–8.80 m³/s.

A changing surveyed shoreline reduced the first count to 451 but worsened the second to 204. The latter improved to 144 against 172 with a stricter 90% rule on both labels and terrain. The separate Jones Tract 300 ft³/s scale missed 98 and 153, but lost 92 to 91 on one later spatial half. None passed every criterion. All 416 storage checks closed within 0.000005 m³.

In the 30 March partial view, QA_PIXEL marked 388 of 1,270 common cells wet and LEDAPS marked 784. Of 1,017 cells shared across 21 March, 30 March and 6 April, 260 appeared wet, dry and wet again under QA_PIXEL, versus two under LEDAPS. With extra cloud clearance the counts were 115 and zero on 517 cells.

A green versus shortwave infrared comparison using small Landsat windows agreed with LEDAPS on all 396 disputed cells on 30 March at zero cutoff and 395 at +0.10. On neighbouring dates it usually agreed with QA_PIXEL. Of 509 original volume-extrapolation errors on common cells, 395 lay where both alternatives contradicted QA_PIXEL. Among 765 unanimous cells the original calculation missed 32. All reported marks were retained.

## Physics

Net removal changed between intervals. Wetted perimeter alone did not explain the timing. A temporary contraction in the 30 March footprint is inconsistent across optical products and cannot support a new drainage or refill pathway on its own.

## Prediction

This is a retrospective comparison using past images at each origin. No operational or independent forecast has been validated.

## Decision

Retain the original labels and show the disagreement separately. Seek independently dated water levels and outflows during the March transition. Do not transfer another island's pumping scale, change the ground or assume a temporary refill.

## Limitations

One previously studied flood, modern terrain and a single common surface cannot establish 1986 drainage operations. The Jones and Twitchell rates came from different islands and years. No later photo estimated a model rate or start state for an earlier issue.

The two water flags and the spectral test use the same camera. Their disagreement does not prove which cells were wet. Two paired replay checks were withheld because the common clear mask fell below 90% coverage.

Near-empty land can give a small count of mistakes while missing every remaining water label. The volume calculation marked all dry on 8 May, missing all ten majority-water cells.

## Reproduction

Follow README.md under tools/validation/delta_flood_front_20261230 using the public historical New Hope event cache and separate private optical windows. Run forward.py, optics.py, spectral.py, overlap.py and verify.py offline. The 96 isolated origin checks and exact output replays passed.

## Record history

- 2026-12-30 · Registered the forward-in-time sequence, support and changing shoreline alternative before generating new scores. Previous studies had used the late photograph to interpolate the intervening extent.
- 2026-12-30 · Registered a second classification, cloud clearance and nonmonotonicity check after the poor 30 March partial-view comparison. No partial picture will estimate a loss.
- 2026-12-30 · Registered a spectral cross-check after the two quality algorithms disagreed. No optical index results had been evaluated.
- 2026-12-30 · Registered a spatial intersection of archived errors and conflicting imagery labels after the spectral diagnostic. No new rate or rerun based on the conflicting labels.
- 2026-12-30 · Finished nine comparisons on both supports, the independent storage and source checks and the optical follow-ups. Repeated offline and verified source and output hashes. No model settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-front-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-front-20261230.json)
