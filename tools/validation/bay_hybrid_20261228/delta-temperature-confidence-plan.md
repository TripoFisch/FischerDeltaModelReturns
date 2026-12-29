# Can a station's prior errors select a reliable temperature anchor?

Registered before evaluation on December 28, 2026 UTC.

Can we preserve the benefit of smoothing unusual starts without suppressing real river changes?

At each start use the preceding seven days of hourly records with the daily and semidiurnal cycles removed. Test the last 25-hour median when the most recent three-hour level is isolated from the preceding 22 hours by more than three normalized median absolute deviations, with 0.1°C scale floor. Separately use the previous seven non-overlapping daily residual differences at the same hour to detect a recurrent offset from the prior daily median, shrink by a typical absolute deviation and subtract only the remaining signed median bias. As an alternative estimate the one-day bias from 28 prior observed solar forecast errors matured by issue, median shrunk by its median standard error. Require 14 valid completed prior days. Same estimator for every station. Retain all targets and poison future inputs.

Require all delta-thermal-anomalies gates against solar. Show changes without the most influential station, and show the paired thermal classification separately. A gain in daily temperature does not imply more reliable fish guidance.

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.
