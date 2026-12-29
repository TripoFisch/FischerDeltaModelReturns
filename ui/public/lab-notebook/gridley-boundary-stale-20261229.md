# Can a stale gauge still anchor the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-stale-20261229.html) · Gridley flow · 2026-12-29 · completed

The June gauge outage was real, and changing the first day did not help the later missed hours.

## Question

The June 9, 2026 launch had no hourly Gridley measurement for 160 hours. Can an upstream release preserve skill when a late measurement cannot?

## Method

Use the last finite hourly value with both time fields at least one hour old as the standard anchor and carry its age. Keep it in the comparison. Separately compare using a 24-hour freshness guard and substituting Thermalito after three hours of travel, the agency value or their equal blend when GRL is stale. Limit warm-start history to ten days, including pre-agency joins. If no value exists, keep the measured-anchor predictors unsupported. Test excluding recent drop-and-recovery values and flagging potential freezes separately. Do not remove measured targets from primary scores.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

The last measured flow for June 9, 2026 was 160 hours old. Methods requiring measurements during the prior 24 hours were unsupported.

The joined baseline and all three freshness substitutions gave 97.25 m³/s on the measured hours of that issue. Holding the old gauge gave 97.96.

## Physics

A temporary substitute only changes the first day of a one-day join. It cannot repair later boundary errors.

## Prediction

The compared hours cannot distinguish freshness rules for this outage.

## Decision

Keep age and missing coverage visible. Do not reward a method that skips these hours.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-stale-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-stale-20261229.json)
