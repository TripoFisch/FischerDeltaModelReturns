# Can counting the water inside partially flooded cells improve the recession?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-fractions-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Counting the wet share of partially flooded cells modestly improved the average April area estimate, but the advantage depended on the ground used and the loss estimate.

## Question

Do earlier fractional water labels and matching terrain fractions estimate New Hope's April storage better than counting wet cells?

## Method

Use the earlier training pictures on each spatial half. Estimate continuous wet area from valid QA water pixels and invert the same active fine terrain. Keep the surface law and fixed withdrawal comparison. Score each next broad view against the other half.

## Measured

Record classified cell errors, mean absolute wet-fraction error, reconstructed levels, volumes and rates. Repeat with fully observed training cells.

## Results

At fixed removal the 6 April majority error stayed at 98 cells and the 22 April error fell from 153 to 148. Absolute error in wet coverage on 22 April fell from 5.20 to 5.17 percentage points.

Using the earlier images to estimate removal gave 438 rather than 459 errors on 6 April and 173 rather than 172 on 22 April. Requiring complete clear training coverage gave 445 and 156.

The fixed-rate result met the fractional and binary comparisons on three of four April spatial tests at each coverage rule. The remaining comparison prevents adoption. All methods missed the ten remaining majority labels on 8 May.

## Physics

An edge cell can change substantially without passing a binary water threshold. Matching the observed fraction of each footprint gives more information about exposed area, but the relationship between area and stored volume still depends on terrain.

## Prediction

Historical diagnostic using earlier Landsat images and modern terrain. No forecast, independent production benchmark or competitor was scored.

## Decision

Keep fractional error as an additional diagnostic. Retain the original shoreline controls pending an independent event.

## Limitations

Equal weighting uses entire model footprints while hydraulic volume uses active survey samples. Permanent water and missing pixels affect that relationship.

Modern topography may differ from the 1986 shoreline. The fixed rate is a comparison scale from a later event.

## Reproduction

Use the offline steps in tools/validation/delta_flood_storage_20261230/README.md. The replay requires the previously checked New Hope image and terrain caches. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after the soil trial exposed a dependence on the threshold used to define a wet cell, before rebuilding photo fractions.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-fractions-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-fractions-20261230.json)
