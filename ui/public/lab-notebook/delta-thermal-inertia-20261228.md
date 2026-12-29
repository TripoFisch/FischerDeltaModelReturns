# Can multiple heat exchange times improve the seasonal memory?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-inertia-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Changing only thermal memory did not carry across years.

## Question

A large, mixed river and a shallow bank may lose heat at different rates. Do we need more than one response time?

## Method

Use both the one-day and 14-day historical slopes of the absolute anomaly, with equal weighting of fractional-time decays. Second use the historical two-week slope alone. Third use a second-order relaxation with a time constant from the slope at day one and zero instantaneous derivative. Carry normal seasonal change on all three. Require positive, nonamplifying thermal weights and an unaltered level at lead zero.

## Measured

Keep climate rules. No claim about actual layer volumes from temperature alone. No parameter chosen for a specific date or site.

## Results

All three alternative clocks passed in 2024. The direct 14-day rate cut daily errors 16.90% and 15.81% that season.

Two clocks together, the two-week rate and gradual onset all failed the 2026 requirements.

## Physics

Response time inferred from station history cannot identify the depth distribution of moving water.

## Prediction

A good season did not justify switching response laws.

## Decision

Reject all three clock changes.

## Limitations

Historical temperature study from sensor 25, using prior measurement dates without receipt proof. Use January 2019 through December 4 of 2022 as the fixed four partial calendar years of training ending before 2023. Use 142 daily 08 UTC issues July 1 through November 19 in each of 2024 and 2026 for development. No 2025 inputs. Only after selection may we open the same 142 starts in 2023, with a separate record and locked code. Keep all protected project reserves closed. Use both station groups on all shared pairs with at least 18 distinct hourly observations per day. Compare guarded and raw solar and the hold. Require lower daily RMSE, MAE and hourly RMSE over all, week two and day 14 against both solar controls in both groups and years. No worse spaced starts, no station or month loss over 5% and net improvement without largest absolute contributor. Prioritize daily RMSE with equal weight to both years and both groups. No claims of live scoring. No flag promotion without separate tests.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three clock changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-inertia-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-inertia-20261228.json)
