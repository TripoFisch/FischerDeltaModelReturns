# Can a stale gauge still anchor the forecast?

Registered December 29, 2026 UTC before evaluating this experiment.

The June 9, 2026 launch had no hourly Gridley measurement for 160 hours. Can an upstream release preserve skill when a late measurement cannot?

Use the last finite hourly value with both time fields at least one hour old as the standard anchor and carry its age. Keep it in the comparison. Separately compare using a 24-hour freshness guard and substituting Thermalito after three hours of travel, the agency value or their equal blend when GRL is stale. Limit warm-start history to ten days, including pre-agency joins. If no value exists, keep the measured-anchor predictors unsupported. Test excluding recent drop-and-recovery values and flagging potential freezes separately. Do not remove measured targets from primary scores.

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.
