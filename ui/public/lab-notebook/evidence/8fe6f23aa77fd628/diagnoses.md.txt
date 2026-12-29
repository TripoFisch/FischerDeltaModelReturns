# What the late-November peak showed

## Flow at Bend Bridge

One week accounted for 98.4% of the squared flow error at Bend Bridge for the July to November 2024 starts. A daily mean of 1,382.53 m³/s on November 23 compared with 143.20 m³/s forecast five days earlier. The series rose over multiple readings. The upstream Keswick daily mean was only 123.10 m³/s. The relatively steady release could not explain the downstream peak.

After the held comparison we checked the [six archived USGS series](usgs-sources.json) for November 14 through December 1, 2024. Over 409 paired hours at Bend Bridge the two reporting services differed by an average absolute 0.96 m³/s. Agreement of endpoint reports does not imply independent instruments.

The following volumes in millions of cubic metres use complete water days ending November 22 through 28, inclusive. A second calculation moves every incoming series one day earlier as a sensitivity check. No lag was chosen from these results.

Water passing the gauge | Same days | Incoming series one day earlier
---|---:|---:
Keswick | 70.97 | 71.18
Clear Creek | 8.08 | 8.31
Cow Creek | 115.00 | 113.93
Cottonwood Creek | 75.99 | 72.48
Battle Creek | 34.23 | 33.88
Bend Bridge | 381.34 | 381.34
Difference left after summing incoming volumes | 77.07 | 81.56

On the same seven days the four measured tributaries supplied 233.30 million cubic metres. That is about 75% of the water at Bend Bridge above the amount measured at Keswick. All four peaked on the November 23 water day. These totals leave 77.07 million cubic metres unexplained. Additional drainage, travel time, storage, measurement differences and ungauged water can all affect the sum. The upstream and downstream records need not measure exactly the same water over seven days.

The [flow evidence](episode-budget.json) and [USGS checks](tributary-diagnostic.json) are verification only. The trial forecast had no access to these later tributary observations.

## Which temperatures were already wrong at the release?

At each downstream thermometer, split the signed error into the simultaneous inlet error and the error in the downstream temperature difference. Squaring this sum includes a cross term. The components below are RMS magnitudes in °C. They must not be added.

Year and river, July–November starts | Inlet and gauge pairs | Inlet | Along path | Combined | Combined if held
---|---:|---:|---:|---:|---:
2024 Sacramento | 7,576 | 0.196 | 0.348 | 0.395 | 0.589
2024 Feather | 3,779 | 0.762 | 0.146 | 0.754 | 0.944
2026 Sacramento | 7,145 | 0.262 | 0.407 | 0.478 | 0.685
2026 Feather | 3,846 | 0.925 | 0.117 | 0.909 | 1.090

Feather temperature estimates inherited much of their error at the release. On the Sacramento more error accumulated downstream. The [full decomposition](path-budget.json) retains both spring periods, the signed interaction and values by station. A common-day error at two instruments is not a measurement of a parcel's travel.

## A return to the Delta

We applied the release-variability idea to the [earlier Delta calendars](../bay_heatwaves_20261229/README.md) without transferring any future outlet data. The results use the original three-cycle forecast as a further control. Even the mildest variant increased summer RMSE 3.26%. Applying it directly to daily changes increased RMSE 20.48%. Using past forecast errors to adjust the seasonal contribution increased summer RMSE by 12.54% to 13.88%. The regulated-release response is unsuitable as a general estuary rule. Keep every existing Delta forecast unchanged.

[Delta comparison](delta-summary.json) · [Delta station details](delta-details.json)
