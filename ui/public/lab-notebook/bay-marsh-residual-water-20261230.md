# Does seasonal water explain the remaining Liberty and McCormack-Williamson gaps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-marsh-residual-water-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Only 22 of the remaining 974 pool positions looked persistently wet across a full three-by-three pixel neighbourhood. At 104 positions water and land each recurred in different months in both years. Filling the whole gap with permanent water would be misleading.

## Question

Are the 974 unsupported pool positions persistently flooded, intermittent or dry in the previously examined Sentinel scenes?

## Method

Use only the exact earlier eight Sentinel scene crops and published point archives identified in the marsh projection study. Confirm local hash, reference grid, pixel centres, no-data, shadows, cloudy pixels, and class meanings first. Preserve original source geometries and the two approved additions. Resolve parcel-level differences for the 332 and 642 positions, the supported points and unaffected control areas in the same source where covered.

Compare an all-clear-date consensus, a spatial neighbourhood rule that survives a one-pixel shift and a same-season recurrence rule as descriptive alternatives. Separate places with inadequate support, apparent permanent water, seasonality and repeated land evidence. Inspect mixed-pixel and boundary sensitivity. Report both directions of error, date pairs, distance to current water and cloud exclusions. Do not assign an unobserved stage from a satellite label.

Use the original years separately, never present them as independent unseen evidence. If the existing scenes cannot provide new validation, identify repeatable physical targets for future testing only. No map expansion, seed edits, model tuning, or retrieval of additional imagery in this study.

## Measured

Counts and support of missed and supported positions per date, zone and distance, two-year repeatability and mixed-pixel sensitivity.

## Results

Among 332 unsupported Liberty positions, 121 had repeated water at the exact sample, 9 repeated land and 202 mixed observations. Of the 121 wet centres, 114 had at least one land observation within one pixel. Only seven survived a one-pixel shift in every direction.

Among 642 unsupported McCormack-Williamson positions, 80 had repeated water, 358 repeated land, 154 mixed observations and 50 lacked enough clear coverage. Fifteen passed the wet neighbourhood test. Two hundred nineteen passed the same test for dry land.

At Liberty 274 of 332 missing positions were wet in both February views and 131 in both September views. At McCormack-Williamson the corresponding counts were 185 and 53 of 642, with 120 incomplete September pairs. A switch repeating across both years occurred at 85 Liberty and 19 McCormack-Williamson positions.

The current conservative additions retained neighbourhood water at 1,056 of 1,081 Liberty and 687 of 819 McCormack-Williamson positions. None had repeated dry centres. The earlier map still contains three repeatedly dry McCormack-Williamson positions. The two passes agreed exactly.

## Physics

Marsh vegetation, intermittent flooding and mixed shoreline pixels can all affect satellite classifications. A seasonally repeated change is a reason to investigate stage and water exchanges. It cannot by itself identify an inlet, gate or flow rate.

## Prediction

The eight scenes were already examined during mask development. This is a diagnostic split, with no new validation period or forecast claim.

## Decision

Retain the current display mask. Test whether a shift from a single permanent water boundary to a time-dependent wet fraction can be supported by date-specific independent observations. No change to seeds, wetting rules or solver geometry.

## Limitations

The original images have been used before, and seasonal differences in a few images cannot determine inundation hydraulics.

## Reproduction

Read the original Copernicus Sentinel classifications identified in the marsh projection receipts. Use the previous Bay support atlas and reference union. Run season.py with the read-only local image and geometry archive and the output parent containing the atlas and a fresh season subdirectory. Compare season/counts.json.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Applied predeclared rules to the archived imagery and documented adverse classifications on both sides of the current shoreline.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-marsh-residual-water-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-marsh-residual-water-20261230.json)
