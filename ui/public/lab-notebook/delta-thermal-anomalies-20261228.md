# Do weather anomalies and local water temperatures decay together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-anomalies-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Decay of the latest temperature departure harmed both groups.

## Question

Can we narrow daily and fortnight errors using only temperatures known by the issue cutoff?

## Method

Use the same prior 180 days as the existing solar method. Fit each available station to delayed clear-sky input. Form the daily leave-one-out median residual across at least three interior peers. Estimate two lag-one memory coefficients on consecutive prior days for the shared and local residuals, bounded between zero and one with at least 30 pairs. Apply only their change to the existing solar plus tidal estimate. Compare with independent local decay and with retaining the recent seven-day median of the local residual. Fall back to solar on insufficient history.

## Measured

Require improvement over delayed sun in daily RMSE, daily MAE and hourly RMSE for both groups overall, week two and day 14. No full-window station or monthly daily RMSE loss above 5%, and no worse overall spaced-start RMSE in either group. Keep the original hold and weekly comparisons.

## Results

The solar control had daily error 1.2273°C on 10,711 inflow days and 0.9088°C on 11,002 interior days. Regional relaxation raised those errors 6.36% and 5.13%.

Local relaxation lost 2.25% and 4.31%. Using the seven-day median lost 0.40% and 5.36%.

## Physics

A short history mixes persistent seasonal change with passing weather.

## Prediction

None justified a replacement in either group.

## Decision

Reject short-memory relaxation. Keep hourly phases and the solar reference.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject short-memory relaxation. Keep hourly phases and the solar reference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-anomalies-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-anomalies-20261228.json)
