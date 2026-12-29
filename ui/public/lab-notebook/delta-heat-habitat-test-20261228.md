# Does the selected temperature forecast improve thermal range warnings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-habitat-test-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Lower temperature errors improved most warning checks but missed the consistency requirement.

## Question

Lower error matters for fishing only if it improves the temperature information being used.

## Method

Keep the same white and green sturgeon temperature intervals as previous notebooks. Compare confidence to guard on pure temperature range crossings by group and lead window. Also check a half-degree ambiguity zone without removing observations from the primary result. Report both false and missed warnings and missing denominators.

## Measured

Require no worse balanced error on all eight supported checks per group per season, no false certainty if one state has no observations, and no recommendation for a biological outcome. Failure blocks any change to warnings.

## Results

Balanced classification error improved in 42 of 48 temperature-range checks. All sixteen improved in 2023 and all sixteen in 2026.

In 2024 five river and one interior comparison became worse. Removing observations within 0.5°C of an edge still left five adverse river results. The primary counts include these observations.

## Physics

The intervals represent water temperature alone. They do not measure fish presence, behavior or catch.

## Prediction

The registered all-range criterion failed despite a successful temperature forecast.

## Decision

Keep the existing biological warnings unchanged.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the existing biological warnings unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-habitat-test-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-habitat-test-20261228.json)
