# Can a noisy anchor be detected before a forecast?

Registered before evaluation on December 28, 2026 UTC.

Can we correct an unsupported jump without removing actual weather?

Compute one-hour forecast innovations from the de-cycled temperatures and compare the final change to the preceding six days. Use median and normalized median absolute deviation with a 0.1°C floor. Compare a three-scale cap on the final innovation, an isolated robust level from a 25-hour straight line applied only beyond that cap, and a continuous correction weighted by the line residual variance versus the last-hour innovation. Apply the same method at each site without dropping measurements.

Require original overall, lead, site and monthly checks. Show flag errors, both signs of change and affected issue counts. Evidence for an unstable anchor does not establish sensor failure.

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.
