# Can a wave seen farther south improve the next tide in the Bay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-incoming-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Using earlier water levels to the south improved the next 48 hours by 0.88%, below the registered minimum. Half speed made the average worse.

## Question

Do recent water-level anomalies at Port San Luis and Monterey reveal a near-term signal before it reaches Point Reyes?

## Method

Use the same seven coastal and Bay targets and only measurements available before the 09 UTC launch. Port San Luis, Monterey and Point Reyes are ordered from south to north. Use straight UTM distances between their recorded positions as a lower-bound coastal distance. With each donor’s own 2020 astronomical fit, remove the preceding 72-hour anomaly and the equilibrium pressure anomaly. Point Reyes uses the San Francisco barometer. Measure a residual relative to the donor’s own local vertical reference. Use an average over the latest 25 hourly residuals ending at each allowed donor clock, requiring 20 valid hours. No target enters a donor.

At speed 3 m/s poleward, sample the nearest qualifying southern donor whose calculated departure predates the cutoff. Use a whole-hour departure rounded down and the donor’s own earlier pressure series. Take the correction relative to the donor’s own earlier 72-hour mean, and taper it to zero by hour 48. Retain two alternatives, half speed and a purely local anomaly held at Point Reyes. Also repeat without subtracting atmospheric pressure. Beyond hour 48 return exactly to the seven-day weighted tide. If a donor has too little support, leave the parent unchanged and record that fact.

## Measured

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Compare the first 48 hours against the weighted tide and the same tide with a local-only correction. Require 1% RMSE reduction over 48 hours across available Bay stations, no site over 5% worse, some improvement after removing any one start, and no sign reversal at the five-hour cutoff. Require at least four launches with usable upstream observations. Report 14-day error for context and verify that weeks after the correction are identical to the parent. Retain all failures without re-estimating speed.

## Results

The weighted tide missed by 5.941 cm, the pressure-corrected southern signal by 5.888 cm and the half-speed trial by 6.032 cm. A Point Reyes anomaly alone gave 5.972 cm.

A southern correction without removing pressure gave 5.874 cm. At its weakest station it lost more than 6% to the local correction. Omitting one start could reverse its advantage over that same reference.

All departures preceded the observation cutoff. After 48 hours the series are identical to the parent. Straight shortcuts between these gauges cross substantial mapped land.

## Physics

Recent coastal observations can share a low-frequency anomaly. The result does not establish a measured wave or support treating straight donor distances as ocean routes.

## Prediction

The primary gain is smaller than required and the alternatives fail robustness or station tests.

## Decision

Reject this donor timing as a replacement. Preserve its measurement clocks and compare spatial weather forcing separately.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

A tide-gauge anomaly cannot establish a measured Kelvin wave. Distance along a bank, winds and season can affect the relationship. The correction assumes that low-frequency changes are shared between Point Reyes and the Bay.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this donor timing as a replacement. Preserve its measurement clocks and compare spatial weather forcing separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-incoming-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-incoming-20261229.json)
