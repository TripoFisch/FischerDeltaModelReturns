# How much of the channel and reported river difference can rounding explain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-precision-20261229.html) · USGS visit-level accounting · 2026-12-29 · completed

Only ten of the 21 signed sums agree at printed decimal resolution. Coarser three-digit reporting could explain all 21.

## Question

Do reported digits, instrument categories or flags change the apparent size of disagreement?

## Method

Use half a final displayed decimal unit per channel and field record. Add the uncertainty intervals and test overlap without assigning precision to missing digits. Contrast plausible coarser significant-figure rounding and a 5% error stress. Compare single-row controls and simultaneous components with equal-station weighting and deleting each site. Keep quality flags and visit multiplicity separate.

## Measured

Reported digits give numerical resolution only. Do not infer instrument calibration or field accuracy from displayed precision or agreement with a summary calculated by the same agency.

## Results

Median absolute discrepancy was 1.96 cubic feet per second and the maximum was 100. All 21 passed the 1% and 5% comparisons.

Of 2,015 single-channel controls, 1,994 were exact, 1,998 passed 1% and three failed even 5%. The signed comparisons retain instrument, quality and visit groups.

## Physics

Written digits bound arithmetic rounding under a stated reporting convention. A coarser reporting test does not establish the actual rounding rule.

## Prediction

Meter uncertainty is unresolved even for an exact match. Neither interval is a confidence bound on the underlying flow.

## Decision

Retain the high discrepancies for source review. Keep meter error separate from rounding.

## Limitations

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.

The agency's river total may come from the same measured components and the field record can be revised. Supplied discharge and stage test the shape relations only. The operating store, model and forecasts remain unchanged.

## Reproduction

Use the offline replay in reproduce.md with both original input sets, then compare every regenerated file with evaluated.json.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-precision-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-visits-precision-20261229.json)
