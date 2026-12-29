# Could plausible instrument shifts reverse a forecast ranking?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-metrology-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The pressure gain survives a hypothetical 2 cm target error at each reading, a separate barometer shift and an earlier measurement cutoff.

## Question

How much uncertainty in earlier pressure and elevation readings can the forecast comparison tolerate?

## Method

Keep the registered timestamps and primary weather comparison. Apply a separate two-hour cutoff to all pressure and earlier water-level samples so a sensor averaging interval centered on the named time cannot reach into the last hour. Preserve the five-hour and all-finite checks. Repeat with a constant plus and minus 0.5 hPa change to the earlier observed barometer at each issue, leaving the archived forecast pressure unchanged.

For fixed paired forecasts, measure the smallest uniform bound on individual target elevation perturbations that can reverse the overall squared-error ranking at each gauge. Also calculate a common offset within the issue and a constant offset over the whole record. Include published unadjusted and equally adjusted harmonics, the unaltered local tide and the weighted tide. Quantify the contribution of the single largest paired loss change and compare with a 2 cm hypothetical gauge shift. Keep all actual targets. Do not infer a broken instrument or delete isolated misses from a model discrepancy.

## Measured

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Report each station’s paired hours, the gain or loss in 14-day RMSE, instrument sensitivity and predictor ranking. Compare later specifications as indicative scales only. The sensitivity does not assign a probability of failure or prove original instrument type. No recommendation can rely on an improvement erased by the two-hour cutoff.

## Results

At the seven Bay gauges a worst-direction shift at every target needs at least 3.73 cm to erase the local-tide comparison. Across all ten gauges the minimum is 2.59 cm. Dropping the most influential individual point never reverses the comparison.

Shifting earlier pressures by plus or minus 0.5 hPa moved the Bay error from 6.34 cm to 6.37 or 6.32 cm. An extra hour of observation delay preserved the reduction from 7.09 to 6.35 cm.

The report builder first requested an unavailable hold comparison. We fixed the missing-key check. Earlier scores and registers replayed byte for byte.

## Physics

The bounded target sensitivity is exact for fixed forecasts. The physical scales are indicative. This test cannot certify the actual accuracy, representativeness or maintenance of any installed sensor.

## Prediction

The weather benefit over the local astronomical tide is robust to these particular instrument challenges. Smaller differences against other models still warrant separate uncertainty checks.

## Decision

Retain uncertainty margins with the pressure result. Keep the original targets and flags intact.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

A pressure measurement labelled 08 UTC may average samples on both sides of 08 UTC. The strict timing sensitivity is separate from any assumptions about delivery or later revision.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The subset report asked for the absent hold comparator and halted before metrology or SFBOFS scoring. Restrict the automatic score comparisons to supplied model names. Keep the original lock, hash the earlier outputs and check for byte-identical replay. No rule, prediction or sample selection changes.
- 2026-12-29 · Retain uncertainty margins with the pressure result. Keep the original targets and flags intact.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-metrology-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-metrology-20261229.json)
