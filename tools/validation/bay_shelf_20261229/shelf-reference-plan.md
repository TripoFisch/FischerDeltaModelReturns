# How much of the apparent tide advantage comes from having a recent observation?

Does the pressure-adjusted local tide outperform a published tide given the same causal adjustment?

## Design

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Compare CO-OPS harmonic predictions at exact station times against both their original values and a version given the same trailing 72-hour correction as our fitted tide. Add the identical atmospheric correction to this adjusted external tide as a third comparison. Keep holding the latest finite earlier observation as another baseline and the 15-term Sturgeon tide from the original annual procedure as a development reference. Record absolute level and centered shape, daily winners and magnitude. A locally adjusted external harmonic is an experiment of ours. The original published prediction retains its source identity.

## Evidence and decision

On the 14 fixed dates, require 90% of the exact hourly targets per station per band. Report errors for all 14 days, hours 1–48, days 3–7, week two and day 14, plus daily results and start-deletion sensitivity. Use station-equal RMSE over common eligible launches per site, MAE and signed bias in metres. The primary panel requires at least four starts per station in every band, with an additional simultaneous-gauge comparison. Keep data-poor sites visible. A successful pressure replication requires at least 1% lower 14-day and week-two station-mean RMSE than the unaltered tide, no increase during hours 1–48 or day 14, no station deterioration over 5% in any band, and some improvement over 14 days with each single launch removed. The improvement must stay positive on delayed inputs and all finite targets. No new pressure coefficient may be fitted to 2021 observations.

For each reference, report matched station wins, ties, losses and raw RMSE changes. A lower mean score alone is insufficient to claim superiority across stations. A published harmonic is compared as a product at a stated time, with no claim of beating an archived operational surge model.

## Calendar and protection

New study alongside Sturgeon 2.1.3 (d4fb95ab) using public NOAA coastal water, tide and meteorological records. The fit uses January 1 through December 27, 2020, the same 362 daily blocks as the previous harmonic fit. The only test calendar is 09 UTC every 21 days from January 5 through October 5, 2021 inclusive. Score hours 1–336, ending October 19 or earlier. Use 59 days of history before each launch, including late 2020 when needed. No post-issue measurements enter the predictors. Use no records after October 2021, no C97 holdout windows, no regional Delta data or other protected observations. The years were chosen before any data access for this comparison. Lock the proposed numerical intervention before measuring its accuracy. Preserve all unavailable inputs and any diverging source identities.

Historical gauge timestamps cannot prove timely availability or exclude retrospective corrections. These are reconstructions with dated weather inputs where supported. Published NOAA tidal harmonics are a historical-reference product, with no evidence of their original issue vintage. The GEFS atmospheric control is a forcing, not a competing tide model. No claims of a live forecast or an improvement to model discharge. No deployment.

## Limits

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.
