# How far should the forecast trust a historic seasonal baseline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-confidence-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Allowing for differences across years passed both development seasons.

## Question

Natural year-to-year differences and sensor offsets can limit the value of a historical average even when it improves most dates.

## Method

Use two independently specified priors for the seasonal correction relative to the guard. First give equal weight to retaining the level and to following the seasonal curve, the neutral midpoint when neither estimate has a known advantage. Second use the fraction of annual-curve differences explained by the within-season signal, estimated from historical between-year variance versus pooled anomaly variance. Third weight by local uncertainty using prior 28 days of daily thermal departures against their historical spread. No lookup of particular stations or months.

## Measured

Apply climate checks unchanged and preserve the observed starting temperature. Consider all registered confidence, cycle and inertia alternatives together before unlocking 2023.

## Results

Weighting the seasonal response by historical confidence cut guarded daily error 12.76% in rivers and 9.99% inside in 2024, then 13.97% and 12.72% in 2026.

A neutral half blend also passed, with respective reductions 9.99%, 7.41%, 11.35% and 10.45%. Using only recent departures failed to transfer.

## Physics

The ratio of residual variance to residual plus between-year variance bounds the correction. It is a weighting rule with no claim to a calibrated probability.

## Prediction

Confidence had lower daily error in both groups and years. The maximum monthly penalties in 2026 were below 4%.

## Decision

Select the historical confidence rule alone for independent testing.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Select the historical confidence rule alone for independent testing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-confidence-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-confidence-20261228.json)
