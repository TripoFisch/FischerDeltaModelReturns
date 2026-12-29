# Can the afterbay's heat storage improve the outlet forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-exchange-20261229.html) · Feather River outlet temperatures · 2026-12-29 · completed

None of 30 release and heat-storage combinations improved the existing FTA temperature error in any of the three summers.

## Question

Does drag from slower heat exchange or a different effective mixing volume improve daily release temperatures?

## Method

Represent Afterbay return temperature as a mixed store with observed initial volume, a diversion-pool or hatchery temperature proxy, inferred return flow and atmospheric forcing from the earlier GEFS issues. Test full and partial effective volume, an empirical temperature relaxation and a held return control. Select on the 2023 physical record only. Preserve causal checks and sensitivity to the unverified intake and mixing assumptions.

## Measured

Preserve every trial and denominator. Require lower hourly and daily temperature RMSE and mean absolute error in both development and transfer at matched locations and on day 14. Require no extra joint or separate warm misses or false alarms, no loss on clean observations or at the other downstream sites, and a causal cutoff check. Empty support remains unknown. A date-matched independent issued water-temperature forecast is required to claim a competitor result.

## Results

The best 2023 return trial held the inferred return temperature and initial low-branch flow. Its daily RMSE was 1.501°C against 1.496°C.

The selected estimate reached 1.042°C against 0.813°C in 2024 and 0.861°C against 0.782°C in 2026. Even the best 2024 alternative reached only 0.973°C.

## Physics

The stirred tank preserved equilibrium in synthetic checks. The effective volume, intake temperature, pump exchanges and heat forcing remain uncertain.

## Prediction

Measured initial storage and a weather-driven return did not improve the outlet forecast.

## Decision

Reject the new return estimates. Seek direct temperature and operating measurements.

## Limitations

Historical Feather River investigation. Dates ending June 16–17, 2024 and June 15–17, 2026 were known failures and are explicit diagnostics. The broader 39 starts per year in May, June and July were studied previously. Use no 2025 observations. Only documented station matches and issue-eligible predictors may support forecasts. Measured future inputs diagnose the process only. Temperature screens are water conditions and cannot establish fish exposure or operational cause. No production change.

The later measurements were already known for the downstream stations. The new branch records were locked separately. Reconstructed issue-hour inputs cannot establish original reporting delays.

## Reproduction

Follow the isolated offline replay with matching Feather River archives and run python -B verify_outlets.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-outlets-exchange-20261229.json)
