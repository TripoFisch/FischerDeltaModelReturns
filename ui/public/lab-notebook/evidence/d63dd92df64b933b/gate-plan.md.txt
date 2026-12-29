# Can the forecast distinguish an operator schedule from a weather-driven change?

Registered December 29, 2026 UTC before evaluating this experiment.

When releases remain nearly steady, is it useful to preserve only scheduled changes in the agency forecast?

Test a separate proposed gate model that attributes large coherent changes in the issued Gridley forecast to managed shifts. Identify sustained changes by fixed 3- or 6-hour median differences, require the historical pulse magnitude or half that magnitude, and retain a no-threshold control. Compare preserving measured level plus any major changes, carrying recent release after allowance for the observed release-flow difference, and a partial blend with the normal transition. Do not assume access to actual future gate settings. Select on 2023 hourly RMSE.

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.
