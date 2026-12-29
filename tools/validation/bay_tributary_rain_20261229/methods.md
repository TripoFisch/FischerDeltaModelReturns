# From the mountains to Bend Bridge

The [earlier diagnosis](../bay_thermal_source_20261229/diagnoses.md) found that one late-November storm caused almost all the summer-start squared error at Bend Bridge. Water arriving from four tributaries explained about three quarters of the rise beyond the upstream discharge. We asked if a forecast could see that rise before it reached the Sacramento River.

## Clock and eligibility

All times below are UTC unless specified otherwise. The source hour for every model is 12 on the indicated day. Only the NOAA GEFS control, the CNRFC deterministic forecast and the HEFS ensemble bearing that source hour qualify. Their individual Last-Modified times must be later than the nominal issue and earlier than 08 the following morning, a conservative launch allowance of 20 hours. Forecast day 1 covers the 24 hours beginning at that allowance, day 14 the last of 336 elapsed hours. Actual remaining lead depends on source publication. Chronology supports a reconstructed test only. The archive does not tell us when a live runner received each revision.

We accept only West Coast standard-time dates so a local daily mean starts at 08 and ends just before 08 the next day. The official USGS day labelled November 22 and the earlier study's day **ending** November 23 describe nearly the same window. The former uses the start date. The earlier average used the last 24 sampled hours including the final 08 reading. On the peak day the Bend value is 1,396 m³/s in the USGS daily archive, 1,399 in a mean of USGS on-hour readings beginning at midnight local time and 1,390 in the same hours ending at midnight. The [exact-clock check](november-peak.json) retains both calculations plus the timing of the hourly peak. No time shift was chosen to improve a score.

The last usable instantaneous reading comes from 07–10 on the nominal issue date. The preceding 28 daily flows end at 08 on or before that date. Inputs exclude the entire daily mean containing launch observations. A replay with today's daily mean and every future gauge value removed must give exactly the same point forecasts and intervals. This tests the software cutoff. Daily and instantaneous gauge values were downloaded much later and may include corrections. The constraints do not prove that USGS quality-controlled data were already available two hours after a day ended. The raw hold is an additional reference using only timestamped readings.

## Forecast inputs and coverage

The November 2024 development issues are the 11th, 14th, 16th, 18th, 19th, 20th, 22nd and 25th. Winter issues are January 3, 10, 17, 24, 31 and February 7, 14 and 21 of 2023. Same-site rain trials use November 11, 18 and 22 against January 3, January 10 and February 21. Adjacent issues overlap. Three rain issues per window cannot estimate year-round performance. The study excludes 2025.

[USGS daily means](observations-dev.json) use discharge in cubic feet per second, statistic 00003. The multiplier to m³/s is 0.028316846592. [NOAA's Upper Sacramento definitions](https://www.cnrfc.noaa.gov/documentation/UpperSacramento_definitions.pdf) associate QINE discharge with the following USGS sites. CNRFC values are in thousands of cubic feet per second.

USGS site | Waterway | CNRFC ID | Role
--- | --- | --- | ---
11370500 | Sacramento at Keswick | — | Hold measured regulated flow
11372000 | Clear Creek near Igo | — | Hold measured flow below Whiskeytown
11374000 | Cow Creek near Millville | CWCC1 | Predict and verify
11376000 | Cottonwood Creek | CWAC1 | Predict and verify
11376550 | Battle Creek below Coleman Fish Hatchery | COTC1 | Predict and verify
11377100 | Sacramento above Bend Bridge | BDBC1 | Predict and verify

[HEFS archive help](https://www.cnrfc.noaa.gov/documentation/hourlyHefsCsvDownload.pdf) explains the issue codes. Retain the native hourly members separately at each site. Average all 24 values in each day for each member before taking the mean, median and 10th and 90th percentiles. A missing hour removes the affected day from any joint comparison. No historical member year or cross-station trace identity is assumed. Deterministic forecasts end 240 hours from issue. Nine elapsed days have complete coverage following the 20-hour allowance. The remaining four hours cannot create a tenth daily mean.

## Local terrain and storm motion

[USGS NLDI](https://waterdata.usgs.gov/blog/nldi-intro/) drainage areas are intersected with the native half-degree NOAA grid in EPSG 5070. Every contributing cell is weighted by area. [The geometry check](basins.json) confirms no overlap between the four creek basins. The mapped areas are within 1.1% of the gauge metadata. The largest single cell covers about 82% of Cow Creek, 44% of Cottonwood and 56% of Battle. Even these area weights leave storm detail below the grid unresolved. A single cell at each polygon's centroid is a separate trial.

Four gauged drainage areas and Keswick leave about 1,282 km² of intervening area at Bend. It can contribute runoff, but there is no discharge gauge for its sum. We constrain the additional wet-weather gain by the ratio of that area to the three modelled drainage areas. Measured releases, tributary timing, storage, diversions and gauge error can also influence the residual.

The [survey](terrain.json) uses a bounded [USGS 3DEP](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer) elevation image as modern static support. Elevation distributions use pixel centers in the geographic grid. [NHDPlus mainstem lines](survey-sources.json) are clipped to the basins. Existing geometry may differ from what was available on the historical forecast date. Station speeds follow a log-log fit to USGS channel observations from 2000–22 with discharge above 0.5 m³/s and velocity above 0.01 m/s. The flood speed uses each gauge's own historical 95th percentile of daily discharge, clipped to the surveyed discharge range.

Waterway | Main channel | Terrain middle 90% | Survey pairs | Estimated travel
--- | --- | --- | --- | ---
Cow | 72 km | 167–1,659 m | 239 | 5.7 h
Cottonwood | 101 km | 174–1,606 m | 277 | 11.0 h
Battle | 72 km | 299–2,123 m | 254 | 6.1 h

Estimated travel uses half the upstream mainstem length divided by five thirds of station speed. That factor follows the derivative of discharge with respect to area in a wide rectangular Manning channel at fixed slope and roughness. No direct hillside, channel or floodplain transit measurements support it for these entire catchments. Modern terrain and the field measurements make the speed hypothesis testable. They do not establish that the assumed storage and wave model is complete.

## From rain to runoff

[NOAA GEFS](https://www.ncei.noaa.gov/products/weather-climate-models/global-ensemble-forecast) supplies the control run only. Retrieve 60 individual surface precipitation messages by byte range from each selected forecast. Require continuous six-hour liquid-equivalent accumulations with matching issue, units, level and valid time. Select only cells in the catchments plus their centroid reference cells. Distribute each accumulation uniformly over its six hours. The first 20 hours update the launch state. Subsequent 24-hour windows cover the 14 days, and the final four forecast hours fall outside scoring. No gauge or observed rain is supplied during this update.

For training we used the data of Thornton and colleagues, [Daymet daily surface weather, version 4 R1](https://doi.org/10.3334/ORNLDAAC/2129), ORNL DAAC. Each basin is split into three equal-area strips from west to east in projected coordinates. Each strip supplies a centroid or interior point. Three 1 km pixels averaged together represent an entire historical basin. Real precipitation can vary considerably within and between the strips. [The training checks](training.json) quantify this limitation. All 2018–22 Daymet observations are confined to fitting. The omitted December 31 of 2020 is left missing. Discharge fitting uses approved historical USGS data. Daily values flagged estimated but approved are counted and retained. No observed weather or future boundary enters an evaluation forecast.

In [the daily model](rainfall.py) convert flow to mm/day over the gauged area. From the prior depth flow q, compute

`q_next = base + a × (q − base) + b × rain_today + c × rain_yesterday`

The base is the 10th percentile. Training uses positive excess over base and nonnegative least squares. Clip the retention fraction a to at most 0.995, then scale the rainfall weights to enforce `a + b + c ≤ 1`. That bounds the eventual additional discharge associated with a pulse. The initial partial day uses a 20-hour recession, with no supplied preceding rainfall pulse. The last measured gauge level represents prior wet-up, incompletely. Held flows, base flow and the downstream residual are external terms, so the full river sum is not a closed hydrologic budget.

- **Dynamic threshold.** Multiply rainfall by the fraction P / (P + D), where D falls as initial flow rises. Choose a dry deficit from 20, 50, 100 and 200 mm using only the historical error of the daily step.
- **Soil reservoir.** Retention is remaining space times `1 − exp(−P / capacity)`. The balance drains exponentially. Levels during prediction start from the historical rank of the latest 14-day mean. Choose 40, 100 or 180 mm capacity and 3, 10 or 30 days drainage from the same historical fit. Verification rain cannot enter this initialization.
- **Curve number.** Apply cumulative event runoff with storage `25400 / CN − 254` mm and initial abstraction of 20% of storage. A day with less than 0.01 mm starts a new event. The 59.2, 77 and 89.3 alternatives are [Dry Creek reference values](../../../regions/sf-bay-delta/catchments.json), tests of transfer only. Route the computed excess without adding a second rainfall loss.
- **Storm shapes.** [Historical profiles](analog_rain.py) use nine nearest three-day analogues selected by comparable starting flow, recent change and the forecast rainfall pattern and total. Compare a median, a distance-weighted mean, a scaled excess-flow response and a joint three-stream search. Update initial flow and history only using the predicted profiles. The three-day search may use forecast rain later in the block, never measured weather. Archive the distance and beyond-neighbour counts. The partial first day and extrapolation beyond familiar storms are weak points.
- **Hourly pulses.** [Integrate triangular release curves](pulse_rain.py) for the subdaily rainfall within each issue. Compare a 12-hour center, the surveyed fixed time and a velocity response to forecast runoff limited to the measured range. Keep the historical daily gain, carry the initial recession independently and preserve any water arriving before or beyond the scoring window in the ledger.
- **Snow sensitivity.** For each month, convert only the historical proportion of precipitation on days whose mean temperature exceeded freezing. Use equal weights or allocate DEM pixels to the nearest Daymet point in elevation. Keep the remaining water separate with no assumed melt. This tests a seasonal correction. It cannot identify the freezing height of a specific storm.

## Crossing the junction and evaluating decisions

The [Bend junction](junction_rain.py) adds the three predicted inflows, holds the latest measured Keswick and Clear values and estimates travel and additional runoff on daily 2018–22 water balances. The fitted travel fraction reaches its zero bound at daily resolution. The additional area factor reaches its upper bound of 0.290. Consequently the explicit maximum and the fitted alternatives agree to machine precision. Both limits argue for caution. Residuals are held or relaxed over two days. Other trials use only the inflow sum, a half-day blend, or remove the extra runoff term.

The independent rainfall trials use no CNRFC streamflow. The routed NOAA trial takes the three forecast tributaries as inputs and scores only Bend. Keep those trials and [the corrected and combined forecasts](adj_rain.py) distinct from independent predictions. The same water model and weather errors can affect both sides of a shared-source comparison. The four independent members of the small committee are the linear rule, dynamic threshold, reservoir and scaled analogue. The combined trial averages its mean with HEFS by arithmetic mean, geometric mean or a weight that favors NOAA in already high flows. None of the committee lines is a measured confidence limit.

All comparisons in the [scoring program](score_rain.py) use common observations and valid days. Report station results, each lead, the first and second week, day 14, and the absolute-error 90th percentile. Pooled errors weight each supported gauge-day equally. Large Bend errors can dominate RMSE. High flows use the local 2018–22 95th percentile. Records include missed support, hits, false positives, a repeat excluding flagged observations and stresses treating measured flow as 5% lower or higher. The 5% stress is an illustration of measurement uncertainty, not an accuracy specification.

The range check reports nominal 10th–90th percentile coverage, mean width and the mean of width plus ten times the distance outside the range. Narrower without missing the flow is better. Compare native and anchored forecasts with envelopes that include the last reading, historical flow changes or the independent physical trials. The latter use only jointly available rain issues. Never pool a 3-issue test with an 8-issue reference. The held winter priorities and numerical controls are in [the recorded test design](winter-plan.md) and [code snapshot hashes](before-winter.json).

