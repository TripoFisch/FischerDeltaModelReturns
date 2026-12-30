# Do observed tidal oscillations help hourly temperatures in a second year?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearcycle-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Changing only the daily and tidal swings left hourly errors almost unchanged.

## Question

Can the 2024 statistical forecasts better represent the warmer and cooler hours without changing a single full-day average?

## Method

The full transfer of the 2026 point estimate lost on daily means in 2024. Testing fluctuations alone separates daily heating and tidal exchange from the much larger uncertainty of the underlying weather trajectory.

## Measured

Compare 533,569 historical hourly readings on 22,471 site-days across 142 July to November 2024 launches at six interior gauges and six river or boundary gauges. Daily errors refer to means over identical observed hours.

## Results

Registered before comparing these estimates.

Replacing both components reduced interior hourly error by only 0.000022°C. River error remained near 1.059°C. Daytime hourly errors failed at both groups.

The daily-only and tide-only alternatives each failed part of the hourly comparison. Full daily means were held fixed before verification. Incomplete days produced small changes.

## Physics

An isolated change in the within-day cycle cannot repair a multi-day heat imbalance. The hour groups are fixed local standard time and do not measure sunlight.

## Prediction

No credible hourly improvement emerged. Differences are smaller than plausible instrument and representativeness errors.

## Decision

Reject replacing the fitted components in the historical weather method.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Many starts share the same weather, river events and instrument readings. Atmospheric guidance uses three issued air samples per day. The 2024 statistical water model cannot establish skill of the 2026 hydraulic forecast.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_yearcycle.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:55:10.341108+00:00.
- 2026-12-30 · Reject replacing the fitted components in the historical weather method. Recorded at 2026-12-30T17:58:31.776501+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearcycle-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-yearcycle-20261230.json)
