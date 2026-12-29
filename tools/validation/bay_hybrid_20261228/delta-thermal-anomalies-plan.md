# Do weather anomalies and local water temperatures decay together?

Registered before evaluation on December 28, 2026 UTC.

Can we narrow daily and fortnight errors using only temperatures known by the issue cutoff?

Use the same prior 180 days as the existing solar method. Fit each available station to delayed clear-sky input. Form the daily leave-one-out median residual across at least three interior peers. Estimate two lag-one memory coefficients on consecutive prior days for the shared and local residuals, bounded between zero and one with at least 30 pairs. Apply only their change to the existing solar plus tidal estimate. Compare with independent local decay and with retaining the recent seven-day median of the local residual. Fall back to solar on insufficient history.

Require improvement over delayed sun in daily RMSE, daily MAE and hourly RMSE for both groups overall, week two and day 14. No full-window station or monthly daily RMSE loss above 5%, and no worse overall spaced-start RMSE in either group. Keep the original hold and weekly comparisons.

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.
