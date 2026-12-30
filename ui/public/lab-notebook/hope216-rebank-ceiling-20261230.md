# How much New Hope error is impossible to fix by moving the same wet footprint?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-ceiling-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

At least 95.6 percent of the 6 April prior-loss mistakes cannot be fixed by moving a fixed number of wet samples.

## Question

At each rate and date, how many visible-water errors come from quantity and how many could conceivably be fixed by changing placement?

## Method

Use only the already studied 1986 flood, both rates, the two complementary target halves and earlier area and symmetric camera comparisons. Keep the same antecedent screening, folds and previously approved sensor alternatives. No new hydrographs. Calculate per-date lower bounds with actual observations held fixed. This diagnostic sees the target water map only after each prediction is complete.

For binary coverage constrained to the same number of wet pixels, count the unavoidable absolute wet-count difference. For unchanged predicted fractions permit arbitrary permutation onto observed wet and dry labels and compute the minimum squared error by monotone rearrangement. Also permit arbitrary cover between zero and one preserving the total covered surface over evaluated cells. Derive the least possible squared error given only this total. Cross-check all bounds with exhaustive small rearrangements and independently constrained optimization. Do not present a target-derived oracle as a forecasting method.

Check the whole footprint together and the stronger version preserving each target half, core and fringe separately. Include per-label ambiguity in wet count using both available April flags. Report whether the known broad rate errors persist even if disputed pixels are resolved in the most favorable way. Avoid interpreting a pixel count as discharge.

## Measured

Report the total error, non-relocatable component, maximum potential improvement, signed overprediction or deficit, disputed wet-count range and geometric limits. Test equality, all-wet, all-dry and missing support explicitly.

## Results

The area calculation marked 21,903 wet samples against 17,280 on 6 April under the prior-loss proxy. Even optimal placement leaves 4,623 of 4,837 mistakes. Preserving individual totals within each spatial half and zone raises the lower bound to 4,765.

With fixed loss, only 87 of 951 errors are unavoidable at the given wet count on 6 April. On 22 April that bound is 19 of 1,349. In the previous-loss test it is 423 of 1,651 on the second date, with too little visible water instead of too much.

Even if every disputed pixel is assigned favorably, the earlier inferred loss leaves at least 4,331 excess wet samples on the first common pair and at least 81 missing samples on the second.

Thirty-six small controls passed all 120 permutations per case and comparison against constrained numerical optimization. The fractional lower bounds preserve either the fraction histogram or only total covered area.

## Physics

The first large miss under the previous-loss proxy is mostly a mismatch in amount. The fixed comparison leaves far greater scope for improving the shoreline. Neither count establishes the physical volume withdrawn.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Investigate the loss interval using observed area bounds. These best-case rearrangements use target labels and are excluded from predictions.

## Limitations

A fixed count or summed fraction is only one observation constraint. Depth is not known. Different water volumes can share the same apparent area. Conditions after the earlier view include unobserved operations.

The 95.6 percent bound applies to one proxy, date, primary label and supported footprint at a fixed count. It does not apply to the full model or to changes in wet amount.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:23:08.685673+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-ceiling-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-ceiling-20261230.json)
