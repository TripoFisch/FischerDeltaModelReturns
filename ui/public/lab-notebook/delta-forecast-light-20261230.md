# Can forecast sunlight replace the Delta cloud proxy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-forecast-light-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Replacing the weekly sunlight proxy with archived solar forecasts improved Rio Vista but increased Delta-wide water temperature error. Conserving the incoming energy within each hour did not remove the loss.

## Question

Does predicted surface solar energy improve water temperatures, especially in the western Delta?

## Method

Preserve forecast mean energy when distributing it to water steps. Compare with constant interval power and a model of cloud effects on longwave heating.

## Measured

Energy budgets, coverage, control hashes and gauge temperature errors by region, period and lead.

## Results

Seven 336-hour radiation series passed the separate source checks. Across 2,352 hourly intervals, the largest error in redistributing energy to five-minute steps was below 0.000001 J/m². No fully dark interval carried positive energy. The unscored two-hour tails on six dates were dark under both inputs.

On 50,954 quarter hours the new sunlight scored 1.035 °C, compared with 0.870 °C for the earlier weather method L and 1.032 °C for fallback. Distributing power uniformly instead scored 1.035 °C. Inferring daytime cloud from sunlight for longwave heating scored 0.990 °C.

Mean absorbed solar power fell by 18.63 W/m². Inferred cloud added back 5.16 W/m² as longwave heat. The largest relative heat imbalance was below 3.7 parts per billion.

The primary trial beat L on one start and fallback on four. Rio Vista improved from 0.481 to 0.440 °C, but on September 18 still scored 0.355 against 0.221 °C for fallback. OH4 rose from 0.897 to 1.277 °C.

On 50,345 matched times, holding scored 0.847 °C, L 0.871 °C and the new solar method 1.027 °C. Even in week two the new method trailed holding, 1.033 versus 0.965 °C.

## Physics

The same interval energy with two different within-hour shapes produced nearly identical errors. Neither sunlight alone nor sunlight with inferred cloud represents a complete local heat budget.

## Prediction

The loss against the previous weather treatment was geographically uneven. Applying one point forecast to the entire area failed the predeclared comparisons.

## Decision

Reject uniform replacement of the solar input. Retain the interval checks for future spatial weather trials.

## Limitations

Seven historical development starts, six thermometers and incomplete final days. Later retrievals and reconstructed water flows prevent an issued forecast claim. No reserved verification dates were used.

The radiation feed interpolates 1,566 hourly values from coarser support. The archive checks verify timing and sampled energy, not local radiation accuracy. No complete matching forecast longwave series was available.

## Reproduction

Use the linked replay guide and the frozen input digests. The five consistency tests use synthetic inputs and aggregate tables. Full reproduction requires the reference archive.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject uniform replacement of the solar input. Retain the interval checks for future spatial weather trials.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-forecast-light-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-forecast-light-20261230.json)
