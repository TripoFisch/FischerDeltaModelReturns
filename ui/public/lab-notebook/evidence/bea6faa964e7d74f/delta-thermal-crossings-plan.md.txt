# Would a better temperature forecast change what we tell people about fish?

Registered before evaluation on December 28, 2026 UTC.

How often does each prediction place daily temperature on the wrong side of the model's observed sturgeon ranges?

Compare daily means on matched hours to the two temperature ranges in fishing.toml. Record predicted inside when observed outside, predicted outside when observed inside, and both correct cases for each group through days 1 to 7, 8 to 14 and day 14. Include all registered methods, no conditioning on a catch or forecast success. Report sensitivity excluding observations within 0.3°C of either boundary.

Require lower balanced misclassification for both groups and both species where there are at least 20 days in each class. Report counts and coverage. The test concerns thermal flags only and says nothing about fish presence or safety.

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.
