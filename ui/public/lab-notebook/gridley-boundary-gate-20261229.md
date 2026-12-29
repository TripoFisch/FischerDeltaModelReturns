# Can the forecast distinguish an operator schedule from a weather-driven change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-gate-20261229.html) · Gridley flow · 2026-12-29 · completed

A threshold on forecast changes could not recover an operating schedule.

## Question

When releases remain nearly steady, is it useful to preserve only scheduled changes in the agency forecast?

## Method

Test a separate proposed gate model that attributes large coherent changes in the issued Gridley forecast to managed shifts. Identify sustained changes by fixed 3- or 6-hour median differences, require the historical pulse magnitude or half that magnitude, and retain a no-threshold control. Compare preserving measured level plus any major changes, carrying recent release after allowance for the observed release-flow difference, and a partial blend with the normal transition. Do not assume access to actual future gate settings. Select on 2023 hourly RMSE.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

The six-hour gate gave 25.31 against 24.78 m³/s in summer 2024, and 51.66 against 50.75 in summer 2026.

Winter error fell from 80.71 to 79.00 but this gate missed 925 changed hours and produced 200 false calls. Holding the gauge gave 62.69.

## Physics

A forecast block that crosses a threshold need not represent an operator command.

## Prediction

The inferred steps lost important timing information. Applying a partial blend did not fix that.

## Decision

Reject the inferred operating rule. Seek dated operator schedules.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-gate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-gate-20261229.json)
