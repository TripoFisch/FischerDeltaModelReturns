# Does an independently routed release beat the shared provider input?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-release-20261229.html) · Gridley flow · 2026-12-29 · completed

The release control looked stronger with later observations than at the provider cutoff.

## Question

Can launch-time discharge and storage conditions alone predict the downstream departure from steady flow?

## Method

Build provider-free controls using measured total release and the recent loss or gain between THA and GRL. Compare preserved station offset, trailing discharge ratio, an exponentially relaxing estimate of missing water and a response conditioned on release regime. Test propagation through the fixed three-hour delay and selected dispersed path. Fit only on pre-2023 records. Compare at provider issue as well as the later application launch. Select using 2023 hourly RMSE.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

Summer 2023 selected the latest release alone at 83.24 m³/s. At the later launch the control beat the agency mean by root mean square error in both later summers, but had larger mean absolute errors.

Through 336 hours from bulletin time the release control lost both summers at the earlier cutoff. It beat winter NOAA 63.73 to 77.64 but lost to holding steady at 60.33.

## Physics

The last release describes an upstream state. Future withdrawals and commands remain unknown.

## Prediction

The summer wins depend on timing and the choice of error statistic.

## Decision

Retain the independent control. No competitor or replacement claim.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-release-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-release-20261229.json)
