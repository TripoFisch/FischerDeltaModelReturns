# Would grouped observed channels change the fitted river geometry?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-hydraulic-20261229.html) · USGS visit-level accounting · 2026-12-29 · completed

Grouping selected positive channels does not improve area estimation across the later surveys.

## Question

Can order-independent summary measurements improve area and velocity while preserving actual physical sections?

## Method

Compare the current timestamp store, reversed ingestion, omission of simultaneous groups, and a conditional positive sum accepting only unique field-verified component groups. Hold out later single-channel measurements for shape scoring. Test equal station weighting, unique visits, offset support and whether any gains survive removing the most influenced station. Keep aggregate width only as a diagnostic and retain no derived geometry when survey offsets disagree.

## Measured

Never pool geometry across visibly separate sections, reversed channels, ambiguous sites or later paired outcomes in predictors. A sum improving a mass check need not define a single section.

## Results

Two earlier groups pass the location and written-resolution checks. Across 26 and 30 stations conditional grouping raises logarithmic area error from 0.2906 to 0.2937 in 2023 and 0.3700 to 0.3766 in 2024.

Changing row order or omitting all simultaneous surveys also raises area error in both years. Conditional grouping lowers velocity error from 0.1534 to 0.1513 m/s in 2023 but raises it from 0.1363 to 0.1427 m/s in 2024.

## Physics

Separately measured widths and areas can describe different locations even when reported flows form a credible total.

## Prediction

The adverse area result persists for previously seen offsets. The 2024 area and velocity regressions rule out a shared shape change.

## Decision

Reject the conditional geometry merge and keep all physical sections available for further study.

## Limitations

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.

The agency's river total may come from the same measured components and the field record can be revised. Supplied discharge and stage test the shape relations only. The operating store, model and forecasts remain unchanged.

## Reproduction

Use the offline replay in reproduce.md with both original input sets, then compare every regenerated file with evaluated.json.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-hydraulic-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-visits-hydraulic-20261229.json)
