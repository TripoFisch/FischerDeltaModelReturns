# Forecasting water that joins the Sacramento above Bend Bridge

A weather-driven tributary forecast saw much more of the November flood than holding the river steady. It struggled when the basin was already wet. **Keep the current operational model.** None of the preselected experiments passed the full transfer checks.

This is a Sturgeon 2.1.3 research branch. It compares reconstructions with actual USGS daily mean flows at Cow Creek, Cottonwood Creek, Battle Creek and Bend Bridge. Each competitor uses the same nominal issue and measured day. An issued NOAA weather forecast drives the independent rainfall experiments. The model never receives future observed rain, releases or discharge. Historical revisions to the observations and actual publication receipt times remain uncertain.

## How close were we?

All errors below are root mean squared errors in m³/s. Smaller is better. Each column uses three issues and four stations. The full window has 168 gauge-days, the shorter comparison 108 and day 14 only 12. A single storm can appear in several forecasts. This test cannot estimate skill across a whole year.

Forecast | November 2024 development, 14 days | Winter 2023 transfer, 14 days | Winter days 1–9 | Winter day 14
--- | --- | --- | --- | ---
Hold last measured flow | 412.22 | 260.87 | 236.95 | 242.09
NOAA deterministic | No full window | No full window | 201.08 | No coverage
NOAA HEFS mean | 153.47 | 133.54 | 134.76 | 95.89
Independent rain model with seasonal snow allowance | 150.68 | 169.53 | 170.66 | 45.96
Shared forecast using NOAA and local runoff | 148.67 | 134.35 | 134.44 | 107.84

The independent forecast cut the winter error by 35% versus the last reading, but missed the ensemble benchmark by 27%. On common nine-day windows it beat the deterministic product. Week two as a whole was still worse than the HEFS mean, 178.67 versus 154.18. Day 14 alone gives the opposite impression. With only three issues we cannot rely on that last-day result.

The [frozen selection](winter-plan.md) and [code hashes](before-winter.json) predate winter retrieval. Winter is an unseen historical comparison for this experiment. The model uses modern maps and revised historical gauges. It has never been tested here as an issued live forecast.

## Where did it fail?

Winter gauge | Independent rain model | HEFS mean
--- | --- | ---
Cow Creek | 67.07 | 60.04
Cottonwood Creek | 116.34 | 85.58
Battle Creek | 16.03 | 13.38
Bend Bridge | 310.91 | 245.41

The independent model caught 68 of 89 high-flow gauge-days with 14 false positives. HEFS mean caught 86 with 29 false positives. High flow here is each gauge's historical 95th percentile and has no official flood status. Allowing measured flow to move 5% in either direction did not reverse the overall winter loss. No scored target carried an estimated-data flag in either main panel. Estimated inputs still appear in the historical fitting set.

The largest miss in flow units is at Bend. In the November 18 run the measured daily peak was 1,396 m³/s. The NOAA ensemble mean reached 748. A local soil reservoir reached 1,387 but a day late. It also predicted 597 in Cottonwood Creek against 343 measured. Getting one downstream peak almost right concealed a large error in which channel supplied that water and when.

For the earlier November 11 issue, the actual peak came on elapsed day 11. The simple rain model predicted a maximum of just 289 m³/s at Bend, on day 3. This is a major warning about longer leads. The [hourly timing and storm-volume check](november-peak.json) uses an overlapping storm window specific to each issue. When a launch misses the crest, its remaining maximum is a recession value.

## What about the other issue dates?

The full NOAA archive test covers eight development and eight winter issues. For the winter transfer, the raw HEFS mean across all 448 gauge-days missed by 91.66 m³/s versus 169.32 holding the last reading. Only three issues per window have independent weather trials. It would be wrong to compare the weather-only result with that easier eight-issue panel.

A separate routing experiment used NOAA's three tributary forecasts as inputs instead of forecasting each from rain. At Bend on all eight winter issues this lowered RMSE from 169.31 for the direct HEFS mean to 167.66. The HEFS median was better at 161.76. The same routing increased error in November. It does not earn a model change.

## Can we trust the range?

On the three winter weather issues the nominal NOAA 80% range included 63.7% of readings. Expanding it to include the independent physical alternatives brought coverage to 82.1%, increasing average width from 217 to 254 m³/s. At day 14 coverage rose from 8 of 12 to 11 of 12. November coverage with the wider range remained below target at 76.8%. On the broader winter archive, the native range included only 43.3% of readings, and 46.9% at day 14. There is no evidence here of reliably narrow, calibrated error bars.

## Evidence and next question

- [All November comparisons](results-dev.md) and [all winter comparisons](results-check.md) include the failures and exact shorter-product windows.
- [Methods and data sources](methods.md) explain the calendar, gauge alignment, real drainage areas, velocities, rain and snow assumptions.
- [Offline replay](reproduce.md) and [checksums](receipts.json) separate the study from its local public-input cache.

The next tests should separate errors in forecast rainfall from runoff conversion, then track the same water south to Colusa and Wilkins Slough, where travel time and bypasses can change the crest.

