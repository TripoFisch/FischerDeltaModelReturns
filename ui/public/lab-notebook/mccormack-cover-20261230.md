# How much of the apparent overfilling lies where the camera repeatedly sees vegetation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mccormack-cover-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

In the isolated flooded block, repeated green cover accounts for only part of the disagreement. At the February pass the satellite labelled most contested cells as bare or nonvegetated surface.

## Question

When river stage fills more land than a satellite sees as open water, do the disputed cells show evidence of persistent cover or of intermittent exposure?

## Method

Use the February 2025 native hydraulic state in the measured-stage replay without altering its water volume. Keep the matching optical scene out of the classification of land cover. Classify the seven other previously examined optical scenes independently for each surveyed cell. Treat only SCL 4, 5 and 6 as usable vegetation, bare surface and water. Require a strict majority of the grid cell clear. Require at least four clear dates and a strict water or vegetation majority on all but at most one usable date to call either persistent. Report persistent bare, mixed and unsupported cells separately. Do not infer absence of water beneath canopy.

Measure the number and stored volume of apparent false positives in each category, depth quantiles, and same-date support for vegetation. Keep the model target fixed. Repeat with a one-pixel move of every scene and with just the four 2026 views, requiring at least three usable and unanimity for the latter. Check agreement across spatial halves. Use the static map and the native 1 cm diagnostic as controls.

Test whether a portable prediction of visibility using other dates can distinguish what the camera sees. Contrast the full state against suppressing repeatedly vegetated cells only for the image comparison. Reject a map correction if it misses observed water or relies on future data. All dates are retrospective. A change in mask is not a change in physical storage.

## Measured

False positives, missed open water, m³ of stored water, ground coverage, depth and replication across date sets and grid offsets.

## Results

Of 215 apparently overfilled cells, 77 repeatedly showed vegetation on other dates, eight were repeatedly bare and 130 changed or lacked a consistent class. None of these cells was consistently open water. All had enough dates for a comparison.

The repeatedly vegetated group contained 683,764 of the 1,550,542 disputed m³. Yet on the test image only 22 of these 77 cells had a majority vegetation label. Across all 215, the image showed 30 vegetation majorities and 160 bare majorities. It gave 25 no single majority.

Hiding repeatedly green cells for a simulated camera reduced total disagreements from 215 to 146, but hid eight visibly wet cells. The western and eastern parts improved from 79 and 136 to 60 and 86. The fixed map had just 27 and 84. A 1 cm depth cutoff alone left 206 misses.

Moving the optical grid by one pixel gave 136 to 148 disagreements with the cover rule. Requiring vegetation on every usable 2026 date left 179 disagreements, including five missed water cells. Two independent runs matched exactly.

## Physics

Common green cover is consistent with some concealed water. It does not explain the widespread nonvegetated labels, which can include wet ground. The classified surface cannot determine water depth.

## Prediction

The other seven scenes are later in time. This estimate could not have been issued in February 2025 and is excluded from forecast scoring.

## Decision

Reject the vegetation mask as an operational correction. Preserve the full hydraulic state. Check whether ground connectivity or a difference between local and upstream stage could explain apparent overfilling.

## Limitations

The prescribed-stage calculation isolates a two-dimensional flooded block. In the regional configuration a tidal pool represents this tract instead. The wet cells reported here do not score the operational pool.

SCL indicates the appearance of the surface. A repeatedly green pixel is not evidence of inundation. Seven already examined scenes do not give independent forecast validation. The stage check has one image.

## Reproduction

Use the same archive, terrain helpers and prepared support as mccormack-measured-stage-20261230. With that study's stage/volumes.json present, run python tools/validation/mccormack_cover_20261230/cover.py ARCHIVE SUPPORT. Compare with cover.json. Array position 4 is the unshifted grid.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Compared spatial halves, date sets, static shoreline, alternate depth and nine grid placements. No masking was adopted.
- 2026-12-30 · Independent review identified the need to distinguish this test from the active tidal pool. Clarified scope without changing results.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mccormack-cover-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mccormack-cover-20261230.json)
