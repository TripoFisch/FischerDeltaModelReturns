# Could timestamps, instrument error or access to later measurements explain the outcome?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-stress-20261229.html) · Gridley flow · 2026-12-29 · completed

The winter reversal survived clock and instrument uncertainty tests.

## Question

Do the leading discharge comparisons survive an earlier operational cutoff and reasonable measurement sensitivities?

## Method

Test both daylight-hour interpretations, withhold the latest hour and perturb the preceding measurements and field verification separately by 5%. Repeat with all measurements later than the cutoff excluded. Record the number of matched and excluded pairs separately, including the exact start and end of each provider issue.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

Interpreting JSON as civil time gave 80.82 m³/s against 62.83 for persistence. Leaving another hour out gave 80.70 against 63.04.

Changing the starting gauge by 5% in either direction gave 80.72–80.73 for the usual transition and 57.23–69.83 for persistence. Target perturbations also preserved the ordering.

## Physics

CDEC time fields are useful safeguards but they do not establish exact publication time. A 5% perturbation is a sensitivity case.

## Prediction

The large winter loss to holding steady did not depend on a single clock assumption.

## Decision

Keep both clock variants and separate measurement perturbations in future tests.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-stress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-stress-20261229.json)
