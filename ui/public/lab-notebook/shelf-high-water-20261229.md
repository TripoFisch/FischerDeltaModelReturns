# Does a smaller average error also mean better prediction of high and low tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-high-water-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Forecast pressure improved daily peak heights, yet did not consistently improve the time of high tide.

## Question

Are the water levels and clock times at daily highs and lows closer to the observations when adding forecast pressure?

## Method

Keep all forecast starts, with no extra atmospheric data. Score complete 24-hour forecast days, beginning with hours 1–24. Require all 24 simultaneous hourly values to identify maxima and minima. Compare each predicted daily extremum to the recorded one, recording amplitude error, absolute timing error and swaps of more than six hours. Use the first extremum in an exact tie and do not round to a tidal phase or carry a peak over to another day.

As a separate hourly test, establish the 95th and 5th percentiles from valid 2020 training levels by station. Use these values only for event scoring. Report hits, misses and false alerts of threshold exceedances and RMSE conditional on observed high or low readings. Do not interpret the thresholds as flood limits.

## Measured

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Compare the weighted pressure tide, full 24-hour response, unadjusted control, published harmonic and its equally adjusted form. Report per-site metrics and equal-station averages for 14 days, first 48 hours and week two, retaining the Bay and coastal panels separately. A claim of better high-water predictions requires lower mean peak RMSE and no higher mean peak time error across supported stations in both weeks, plus at least four valid launches per station.

## Results

Bay daily high-water error fell from 6.66 to 5.85 cm and low-water error from 7.41 to 6.77 cm. First-week high-water timing worsened from 0.626 to 0.644 hours. Second-week timing improved from 0.841 to 0.818 hours.

At the other coastal sites the weighted version worsened the high-water time in both weeks. A weather forecast can help the level without picking the right peak among similarly high tides.

For hourly readings over the Bay training-year 95th percentile, the weighted method missed 191 events versus 241. False alerts fell from 271 to 259. The other coast had more false alerts.

## Physics

A slowly changing pressure load can improve elevation without correcting astronomical phase. Selecting different peaks within a day can cause large discrete timing errors.

## Prediction

The combined criterion for improved high-water timing and elevation failed. These percentile events are research diagnostics only.

## Decision

Keep peak heights and timing separate. Make no operational high-water claim.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

Hourly maxima and minima are estimates on a coarse clock. A semidiurnal tide may have two nearly equal highs in a single day. Timing disagreement does not automatically imply a tide propagated at the wrong speed. No operational alert guidance.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep peak heights and timing separate. Make no operational high-water claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-high-water-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-high-water-20261229.json)
