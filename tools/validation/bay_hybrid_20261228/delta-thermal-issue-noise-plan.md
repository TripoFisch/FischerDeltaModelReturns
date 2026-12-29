# How costly is the last thermometer reading?

Registered before evaluation on December 28, 2026 UTC.

Does anchoring a fortnight of predictions on a single observed hour amplify brief errors or incomplete tide removal?

Keep the existing seven-day cycle and donor solar term. Reconstruct the starting level by removing that fitted cycle from each prior hour. Compare the median of the last 5 hours, the median of the last 25 hours and a straight line extrapolated only to the issue reading using the last 25 hours. For the five-hour case require at least three samples. Evaluate separate measurements against the predicted last value from a fit ending earlier. Keep every observation in the benchmark.

Apply delta-thermal-anomalies gates, including worst station and calendar month, plus range diagnostics. Report the fraction of the total change due to each site and repeat without the largest contributor. No gauge deletion.

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.
