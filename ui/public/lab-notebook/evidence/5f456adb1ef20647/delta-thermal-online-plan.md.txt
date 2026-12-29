# Can past forecasts tell us which heat process to trust?

Registered before evaluation on December 28, 2026 UTC.

Can weights learned from completed forecasts capture the change from summer to fall?

On every issue use the most recent 28 completed starts with day-14 verification already available. Fit a convex weight within station and lead day between delayed solar and a 25-hour hold. Require 14 complete lead errors. Alternatives pool leads by week or estimate a single equal-site weight across the group, with existing solar as fallback. No reuse of incomplete forecasts, future readings or weather.

Use delta-thermal-anomalies gates. Check the learning cutoff independently for every contributing start. Include the first cold starts even when the forecast is unchanged.

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.
