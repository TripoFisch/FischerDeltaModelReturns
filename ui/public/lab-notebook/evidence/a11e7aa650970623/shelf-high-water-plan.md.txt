# Does a smaller average error also mean better prediction of high and low tides?

Are the water levels and clock times at daily highs and lows closer to the observations when adding forecast pressure?

## Design

Keep all forecast starts, with no extra atmospheric data. Score complete 24-hour forecast days, beginning with hours 1–24. Require all 24 simultaneous hourly values to identify maxima and minima. Compare each predicted daily extremum to the recorded one, recording amplitude error, absolute timing error and swaps of more than six hours. Use the first extremum in an exact tie and do not round to a tidal phase or carry a peak over to another day.

As a separate hourly test, establish the 95th and 5th percentiles from valid 2020 training levels by station. Use these values only for event scoring. Report hits, misses and false alerts of threshold exceedances and RMSE conditional on observed high or low readings. Do not interpret the thresholds as flood limits.

## Evidence and decision

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Compare the weighted pressure tide, full 24-hour response, unadjusted control, published harmonic and its equally adjusted form. Report per-site metrics and equal-station averages for 14 days, first 48 hours and week two, retaining the Bay and coastal panels separately. A claim of better high-water predictions requires lower mean peak RMSE and no higher mean peak time error across supported stations in both weeks, plus at least four valid launches per station.

## Calendar and protection

New study alongside Sturgeon 2.1.3 (d4fb95ab) using public NOAA coastal water, tide and meteorological records. The fit uses January 1 through December 27, 2020, the same 362 daily blocks as the previous harmonic fit. The only test calendar is 09 UTC every 21 days from January 5 through October 5, 2021 inclusive. Score hours 1–336, ending October 19 or earlier. Use 59 days of history before each launch, including late 2020 when needed. No post-issue measurements enter the predictors. Use no records after October 2021, no C97 holdout windows, no regional Delta data or other protected observations. The years were chosen before any data access for this comparison. Lock the proposed numerical intervention before measuring its accuracy. Preserve all unavailable inputs and any diverging source identities.

Historical gauge timestamps cannot prove timely availability or exclude retrospective corrections. These are reconstructions with dated weather inputs where supported. Published NOAA tidal harmonics are a historical-reference product, with no evidence of their original issue vintage. The GEFS atmospheric control is a forcing, not a competing tide model. No claims of a live forecast or an improvement to model discharge. No deployment.

## Limits

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

Hourly maxima and minima are estimates on a coarse clock. A semidiurnal tide may have two nearly equal highs in a single day. Timing disagreement does not automatically imply a tide propagated at the wrong speed. No operational alert guidance.
