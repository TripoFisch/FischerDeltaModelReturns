# Does the visit stage add real information about river area?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-level-20261229.html) · USGS visit-level accounting · 2026-12-29 · completed

Using measured water level alone to infer area performs worse overall than Sturgeon's discharge-based area law.

## Question

Can station water level distinguish wide, deep or reversed measurements that discharge alone misses?

## Method

Test only unique positive single-channel measurements and unique contemporaneous field height. Use 2017–22 for fitting and 2023–24 as separate previously studied checks. Compare the existing area law at measured discharge with a median prior area, a nonnegative linear stage-area relation and a triangular or trapezoidal section estimate from earlier measured width and depth. Use stage only in an explicit measured-input diagnosis. Report datum jumps, reach offsets, high-stage extrapolation and missing support. Require a minimum eight distinct training visits and two evaluation visits per station.

## Measured

No day-ahead claim from supplied later discharge or stage. Require lower equal-station area error in both years, gains across sites, no widespread damage and block support before retaining a new relation.

## Results

On 169 visits across 26 stations in 2023 and 214 across 30 in 2024, the existing logarithmic area errors are 0.2820 and 0.3105. Integrated width gives 0.3544 and 0.4666, linear area 0.5008 and 0.4381.

Median area and fixed-width depth also lose. Omitting each station in turn leaves the result unchanged. High-stage support falls to five and three matched measurements.

## Physics

A fixed section can translate height into area. Here survey locations change and the stage reports lack a usable datum. Inferred bed displacement reaches 0.79 m at one station without proving physical change.

## Prediction

Each method receives the later discharge or height. Even this favorable measured-input comparison fails the broad improvement test.

## Decision

Reject wholesale stage substitution. Investigate fixed, independently surveyed sections separately.

## Limitations

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.

The agency's river total may come from the same measured components and the field record can be revised. Supplied discharge and stage test the shape relations only. The operating store, model and forecasts remain unchanged.

## Reproduction

Use the offline replay in reproduce.md with both original input sets, then compare every regenerated file with evaluated.json.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-level-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-visits-level-20261229.json)
