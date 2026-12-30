# What does a gauge-driven flood replay get right and wrong at the optical pass?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mccormack-measured-stage-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

In the isolated flooded block, a measured river level fills substantially more of McCormack-Williamson than appears as open water from above. Neither a one-hour timing shift nor separating depressions at their entrance sills closes the gap.

## Question

With the observed river level and the original opening elevations, can the surveyed basin explain open water seen on the one overlapping optical scene?

## Method

Use only the original January 20 through March 15 2025 hourly BEN record in the earlier flooded-ground study. Reuse its Saint-Venant single-tract experiment with no new forcing. Pass in the actual dated structures, use the recorded five-minute step and stop scoring at the February 22 Sentinel-2 acquisition. Reject any accidental substitution of modelled river levels. Document the difference between total water stored and the footprint inferred from a level surface.

Use the existing archive projection and compare the gauge-driven volume allocated over the terrain from the lowest cells up against two alternatives. Assign equal volume using the minimum entrance sill required to reach each cell, and use instantaneous external stage without dynamic storage. A fourth calculation, conditional on cell-level native water depths being accessible, tests direct native inundation. Preserve timing by bracketing the pass and compare a one-hour shift and a 10 cm shift as sensitivity only. Do not optimize a water threshold.

Reproduce all counts, report both directions of disagreement and ambiguity from optical support, and compare the stored volume to the capacity of the apparently wet terrain. Contrast with the fixed map without attributing a gauge-driven replay to forecast skill. One scene cannot promote an operating change. No use of disqualified radar data.

## Measured

Storage, stage, wet area, false dry, false wet, marker and cell support, disagreement at acquisition time, step and datum sensitivity.

## Results

At the 22 February 2025 overpass, 15,711 optical pixel centres covered 627 cells. The image indicates 412 majority-water cells, or 4.112 km². Summing pixel fractions gives 4.119 km². The static map missed 111 wet cells and marked no extra cells wet.

At 19:03:55.979 UTC, the eight bank connections shared a prescribed stage of 1.881 m. The model held 5.903 million m³. All 627 cells held some water, 215 more wet cells than the image. A 1 cm depth test still left 206 more. Neither measure missed a majority-water cell. Some 1.551 million m³ lay in cells lacking a majority of visible water.

The flat and sill-connected allocations both gave 618 wet cells at 1.865 m. The measured external level alone gave 621. Confining all stored water to the visibly wet cells would require 2.243 m on this terrain. This is a capacity check, not evidence of actual level.

Moving the comparison by an hour gave 203 to 212 flat-area misses. Moving the inferred surface by 10 cm gave 202 to 215. All nine 20 m image placements gave more native disagreements than the fixed map. Two runs matched byte for byte. Four hourly checks against the independent step interface agreed within 0.000001 m³. Net exchange closed within 0.000001 m³ throughout the comparison window.

## Physics

The discrepancy is too large to explain by a thin surface film alone. Correcting the hour count and accounting for 2D water movement did not make the image and the prescribed-stage replay equivalent.

## Prediction

The model received measured stage. This exercise scores a footprint, not a forecast.

## Decision

Retain current operation. Check the timing contract separately and distinguish repeatedly vegetated cells from those that switch between wet and dry before using this scene as a hydraulic target.

## Limitations

The prescribed-stage calculation isolates a two-dimensional flooded block. In the regional configuration a tidal pool represents this tract instead. The wet cells reported here do not score the operational pool.

A camera can miss water below vegetation. The river gauge is about 6 km above Dead Horse Cut. Each opening was driven by that single level. This does not reconstruct observed local gradients. The longest interval between recorded levels was five hours, interpolated as in the baseline.

One overlapping scene does not identify the actual wet area, depth or discharge. The 10 cm sensitivity shifts a calculated plane only. It does not rerun the hydraulics. The hourly peak and whole run are reproducibility checks, not independent performance scores.

The 2025 BEN archive assumes a zero gauge datum of 0 ft NAVD88. This replay inherits that assumption. The 10 cm sensitivity is not a bound on datum uncertainty. No historical gauge correction was transferred.

## Reproduction

From the project root, set PYTHONPATH to include tools/validation/mccormack_flood_order_20261230 and tools/validation/bay_marsh_residual_water_20261230 with the project and native package installed. Use the frozen optical archive and the same prepared support directory as the flood-order study, with a writable stage subfolder.

In tools/validation/mccormack_measured_stage_20261230 run python replay.py SUPPORT/stage and python direct.py SUPPORT/stage, then python score.py ARCHIVE SUPPORT using absolute arguments. Compare with score.json. Use the recorded native binary for an identical binary hash.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The original helper skipped one output assuming the initial row was included. The new replay checks output count and verifies times against direct steps. No historical artifacts were overwritten.
- 2026-12-30 · Both native paths and the image scoring replicated independently. No operating change.
- 2026-12-30 · Independent review identified the need to distinguish this test from the active tidal pool. Clarified scope without changing results.
- 2026-12-30 · Made the inherited BEN vertical datum assumption explicit after source review.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mccormack-measured-stage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mccormack-measured-stage-20261230.json)
