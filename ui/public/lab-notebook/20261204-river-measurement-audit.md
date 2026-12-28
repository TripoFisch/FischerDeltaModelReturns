# Upper-river budget audit: small clock errors do not explain the November gap

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-river-measurement-audit.html) · River budgets and transport · 2026-12-04 · completed

The November transfer budget remains substantially negative under the fixed adverse 5% error scenario across all measured boundaries. One-hour mainstem clock shifts change it by less than 1 m³/s. Actual rating uncertainty is still uncalibrated, and no Wilkins or Verona field visit covers the tested windows. These results narrow the diagnosis without inventing a correction or claiming better forecasts.

## Question

How much of the unresolved upper-river budget could be a measurement or timing problem, and what public evidence separates that from unmeasured water and storage?

## Method

The plan was frozen before new field retrieval or sensitivity scoring. Retain all five previously examined April and November windows and every original covered interval; these are attribution diagnostics, not new independent events.

Reproduce all eight signed upper-boundary volumes before sensitivity calculations. Independently integrate absolute flow through reversals so opposite-signed water does not cancel an error contribution.

Evaluate every fixed 2%, 5%, 8%, 10% and 15% adverse fractional-error scenario. Also report the hypothetical single-source change needed to close the ledger and whether it requires a negative multiplier. Apply none of those changes to the source.

Shift Wilkins and Verona timestamps separately by minus one hour, minus 15 minutes, zero, plus 15 minutes and plus one hour. Recompute zero and all shifts on one explicit supported intersection; do not choose a best shift or infer travel time.

Acquire all 2026 public USGS discharge and channel visits for Colusa, Wilkins and Verona, preserving methods, quality, visit IDs and explicit times. Multiple measurements in one visit remain separate only when exact times distinguish them; ambiguous duplicates remain excluded.

Check the existing mainstem stage-reference transformations and fresh Sutter station metadata. Independently audit saved results against immutable SQLite, raw provider records and qualifier files.

## Measured

Five exact covered masks, 40 signed boundary totals, 25 fixed fractional-error scenarios, 50 source-clock cases and hypothetical required-error scales.

Twenty-one ADCP discharge records, available field-versus-continuous pairs, measurement quality, missing corroboration and stage-datum gates.

Independent arithmetic consistency, six focused tests and bounded compute resource use; no solver parameter or production service change.

## Results

The November transfer case has 246 covered hours of 264 nominal hours and an inflow-minus-outflow residual of −69.54 m³/s. Its fixed adverse 5% scenario spans −101.12 to −37.97 m³/s; even the 10% scenario excludes zero. The smallest common adverse fractional envelope that includes zero is 11.01%. These are assumed scenarios, not validated gauge-error bounds.

Full November has 303 covered hours of 336 and a −60.79 m³/s residual; its 5% scenario spans −91.96 to −29.62 m³/s, and its zero-inclusion threshold is 9.75%.

April initialization, release and storm residuals are −22.67, +21.96 and −36.55 m³/s on 68.25, 186 and 123 covered hours. Their common fractional zero-inclusion thresholds are only 3.43%, 1.96% and 2.83%. Those ledgers alone cannot distinguish modest coordinated measurement error from physical storage or lateral exchange.

Closing November transfer by Verona alone would require a 19.97% reduction in its flow. No event-specific field evidence establishes that correction; it was not applied. Other source-specific scales and infeasible negative multipliers are retained in the full receipt.

On the unchanged November transfer mask, the largest absolute change from any declared clock shift is 0.703 m³/s at Wilkins or 0.810 m³/s at Verona. April shift comparisons lose up to 1.5 hours in their explicit common-support intersections. No altered-support result is called an improvement over the original full mask.

Public field records contain nine Colusa, six Wilkins and six Verona discharge measurements, with 17 rated Fair and four Good. None of the Wilkins or Verona visits falls inside the five budget windows. Nineteen comparisons lack supported existing continuous data in the declared caches.

Two Colusa ADCP measurements from one April 23 visit have explicit times about 40 minutes apart. Published continuous flow differs from them by −0.658% and +2.041%. They may calibrate that rating and are corroboration, not independent withheld truth; they do not validate downstream ratings.

Every requested mainstem endpoint has a constant NAVD88-minus-gauge-height difference: −1.28 ft at Wilkins and −0.90 ft at Verona. This is a same-sensor transformation check. BSL metadata confirms NAVD88 from October 2019; SB1–SB3 pages still lack an explicit datum tie and cannot alone support absolute Sutter hypsometry.

All six tests passed locally and on compute. Independent review verified the five masks, 40 old volumes, all 25 scenarios, all 50 clock cases, five reversing Ridge Cut integrals and both Colusa pairs. The job used 0.692 CPU seconds and 117.6 MiB peak memory, with zero swap; the normal worker was restored and weather collection remained active.

## Physics

The evidence rules out the tested hour-scale mainstem clock shifts as a large enough explanation of this November residual. It does not partition the remaining mismatch among gauge-rating error, physical storage and missing water. Modest assumed errors can already encompass the April residuals, so those cases require particular caution.

## Prediction

This is a measurement and water-accounting diagnosis, not a forecast contest. No predictive gain, calibrated uncertainty distribution, complete water-budget closure or independent upper travel-time validation is claimed.

## Decision

Prioritize independently measured omitted sources and storage while retaining measurement error as unresolved. Do not fit a residual-closing bias. Keep all fixed scenarios, sparse field comparisons and failed datum/support gates visible.

## Limitations

Percentage cases are deliberately adverse deterministic allowances, not actual station-specific uncertainties, probabilities or independent-error root-sum-square estimates. Individual-visit quality categories differ from daily-record accuracy descriptions.

Field measurements may underpin the continuous rating, while agency mirrors and stage-reference products can share a sensor. No source here supplies independent continuous ground truth for the full event.

Only Wilkins and Verona received the frozen clock perturbations. The result does not exclude larger, different or tributary-specific clock defects.

The raw flux ledger has not yet assigned all physical storage and lateral exchange. Sensitivity around that residual is not proof that a missing inflow or a gauge error caused it.

Dates are reused, observations may be provisional or revised, and sparse field measurements do not establish event-long accuracy. Flood-wave timing remains distinct from pollutant-particle travel.

## Reproduction

Run the six tests in python/tests/test_river_measurement_audit.py and the documented seven-input command in tools/validation/river_measurement_audit/README.md. The runner refuses changed original volumes, manifests or a reused output directory.

Plan SHA256: fa788686582a8f77df7661141a0b5defe9db769d87eb5dae6f4e65b10ad61142. Full results SHA256: 1794204b05d050216d03aae97b434967d223b5605d5dc193af927d0fd66c0657. The compact public receipt retains all numerical cases and masks.

Canonical result directory: /srv/fdmr-compute/research/budget-salinity-20261204d/measurement-analysis/run1. Source archive SHA256: 62f26b30a981cf016572cec41988e84ca0a1964a37a68b7e9a98ded88c1822ab. Raw metadata, source manifest, execution receipt and independent audit are retained under the same research root.

## Record history

- 2026-12-04 · Opened before new field retrieval and sensitivity outcomes. Declaration timestamp 2026-12-05T01:18:29Z is December 4 locally; earlier budget windows are reused diagnostics, not new holdouts.
- 2026-12-04 · Completed the frozen audit and independent arithmetic review. Final write-up follows outcomes; plan and old results remain unchanged. Multiple measurements within one visit were resolved only by explicit distinct timestamps before scoring; ambiguous duplicates remained excluded.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-river-measurement-audit.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-river-measurement-audit.json)
