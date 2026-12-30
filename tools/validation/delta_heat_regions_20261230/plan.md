# Local wind and the split in water temperature

The earlier weather observations suggest wind speed is more accurately forecast near the sites than at one regional point. A time adjustment to air helped the western water gauges but hurt the inland ones. Test whether a geographic difference in wind-driven heat loss can explain the remaining errors. Use only the same seven development starts in the [forecast join experiment](../delta_temp_transfer_20261230/delta-transfer-join.md). No further issues, holdouts or fitting.

## Frozen inputs

Retain the earlier L air and wind forecast from one verified GFS issue with local weekly clouds and humidity, exactly the same hydraulic solution, surface exchange laws, inflows, drainage and initial water. Keep all inputs through issue unchanged. Verify the L digest and the station control arrays from the prior temperature transfer calculation. Use the existing [marine weather](../delta_marine_air_20261230/README.md) forecasts, native three-hour clock, prior release receipts and speed/direction checks. No measured post-issue weather becomes a model input. No thermometer restart.

Use the distinct forecast cells from the earlier archive, including its central cell. Count the shared Travis and Rush Ranch forecast cell only once. Project the native cell locations and historical DWR centerlines to NAD83 UTM 10N. At each mapped channel midpoint and each weather station use inverse squared horizontal distance to the cell centers. Preserve L for the two extensions outside that grid. Apply the difference between spatial wind speed and the native central forecast to L after issue, interpolating from zero difference at issue and clipping speeds at zero. Preserve L's original 24-hour observation adjustment. Do not change wind by channel or thermometer name.

- V, primary. Average the horizontal wind components then take magnitude. Opposed vectors can cancel.
- S. Average the speeds directly, retaining exposure when vectors differ.
- Q. Use the square root of the weighted squared speeds. This preserves the quadratic component of one evaporation law at common water and air.

## Tests and decision

Validate the predicted speeds at the four weather stations at the same times and against the [earlier measured wind protocol](../delta_marine_air_20261230/join.md), reporting missing support. Use these wind matches separately from the water results. Compare temperature at the same quarter hours, banded leads, six sites, each date and the earlier common holding support. Average station RMS errors within starts then starts equally. Group the three earlier western thermometers (Mallard Island, Beldon Landing, Rio Vista) and three eastern ones (Old River, Holland Cut, Turner Cut) for reporting only. Check September 18 separately including Rio Vista. Preserve individual losses and observations even where the larger group improves.

At each water gauge channel calculate local wind effects on evaporative and sensible power per surface area at fixed L water temperature. Include both original flux laws. Report the signed effect of each part and the corresponding transported change in the actual water solution. This local sensitivity need not explain the temperature change from upstream. Check all temperatures, heat budgets below 1e-7 relative, identical warm histories and a common forecast horizon up to the last valid archive record.

Require lower full-window and day-one measured wind and water RMS error than L, at least five water start wins with improvement after omitting any one date, lower error on both sides of the Delta, and no water station, lead or September Rio Vista error more than 5% above L or fallback. Report comparisons to holding where supported. None of these retrospective results will be deployed.
