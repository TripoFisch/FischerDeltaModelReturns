# Could plausible instrument shifts reverse a forecast ranking?

How much uncertainty in earlier pressure and elevation readings can the forecast comparison tolerate?

## Design

Keep the registered timestamps and primary weather comparison. Apply a separate two-hour cutoff to all pressure and earlier water-level samples so a sensor averaging interval centered on the named time cannot reach into the last hour. Preserve the five-hour and all-finite checks. Repeat with a constant plus and minus 0.5 hPa change to the earlier observed barometer at each issue, leaving the archived forecast pressure unchanged.

For fixed paired forecasts, measure the smallest uniform bound on individual target elevation perturbations that can reverse the overall squared-error ranking at each gauge. Also calculate a common offset within the issue and a constant offset over the whole record. Include published unadjusted and equally adjusted harmonics, the unaltered local tide and the weighted tide. Quantify the contribution of the single largest paired loss change and compare with a 2 cm hypothetical gauge shift. Keep all actual targets. Do not infer a broken instrument or delete isolated misses from a model discrepancy.

## Evidence and decision

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Report each station’s paired hours, the gain or loss in 14-day RMSE, instrument sensitivity and predictor ranking. Compare later specifications as indicative scales only. The sensitivity does not assign a probability of failure or prove original instrument type. No recommendation can rely on an improvement erased by the two-hour cutoff.

## Calendar and protection

New study alongside Sturgeon 2.1.3 (d4fb95ab) using public NOAA coastal water, tide and meteorological records. The fit uses January 1 through December 27, 2020, the same 362 daily blocks as the previous harmonic fit. The only test calendar is 09 UTC every 21 days from January 5 through October 5, 2021 inclusive. Score hours 1–336, ending October 19 or earlier. Use 59 days of history before each launch, including late 2020 when needed. No post-issue measurements enter the predictors. Use no records after October 2021, no C97 holdout windows, no regional Delta data or other protected observations. The years were chosen before any data access for this comparison. Lock the proposed numerical intervention before measuring its accuracy. Preserve all unavailable inputs and any diverging source identities.

Historical gauge timestamps cannot prove timely availability or exclude retrospective corrections. These are reconstructions with dated weather inputs where supported. Published NOAA tidal harmonics are a historical-reference product, with no evidence of their original issue vintage. The GEFS atmospheric control is a forcing, not a competing tide model. No claims of a live forecast or an improvement to model discharge. No deployment.

## Limits

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

A pressure measurement labelled 08 UTC may average samples on both sides of 08 UTC. The strict timing sensitivity is separate from any assumptions about delivery or later revision.
