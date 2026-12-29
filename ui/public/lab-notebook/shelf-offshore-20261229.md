# Do offshore-only pressure cells change the result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-offshore-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Moving pressure farther out to sea helped the 2021 replay. Most of the change survived without a propagating wave.

## Question

Does using a continuous offshore line resolve a loss in a coastal pressure forecast?

## Method

Preserve the original coarse air-pressure line. Independently use the geographically selected connected offshore path from the footprint test and another path one additional half degree seaward where every segment remains at sea. Use the original 24-hour relaxation and seven-day weighting, then the 3 m/s pressure propagation equation on each supported path. Keep the comparison at the original 38°N latitude. Raw archived pressure messages must match the same launch, clocks and units as before. Compare local pressure and poleward propagation each with the unchanged primary pressure treatment. Distinguish a change in anchor pressure from the effect of propagation itself.

## Measured

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

On the 14 fixed dates, require 90% of the exact hourly targets per station per band. Report errors for all 14 days, hours 1–48, days 3–7, week two and day 14, plus daily results and start-deletion sensitivity. Use station-equal RMSE over common eligible launches per site, MAE and signed bias in metres. The primary panel requires at least four starts per station in every band, with an additional simultaneous-gauge comparison. Keep data-poor sites visible. A successful pressure replication requires at least 1% lower 14-day and week-two station-mean RMSE than the weighted tide at the original 38° N, 123° W shelf cell, no increase during hours 1–48 or day 14, no station deterioration over 5% in any band, and some improvement over 14 days with each single launch removed. The improvement must stay positive on delayed inputs and all finite targets. No new pressure coefficient may be fitted to 2021 observations.

## Results

Moving the anchor to 124° W reduced 14-day error from 6.341 to 6.263 cm. Adding poleward propagation gave 6.233 cm. Both passed the original 2021 checks including earlier inputs, finite targets and deletion of each start.

The nearer offshore point alone yielded 6.300 cm, or 6.267 cm with transport. The latter missed the 1% week-two requirement.

A later-year return test failed to retain the larger offshore advantage.

## Physics

An atmospheric cell farther from land can sample a different large-scale pressure forcing. This experiment cannot separate the ocean response from forecast errors in the sampled atmosphere.

## Prediction

The outer versions passed their 2021 comparisons but did not retain the gain across years.

## Decision

Keep the candidate as research evidence only. Defer to the separate return experiment for replacement decisions.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

The weather cell footprint exceeds the width of many coastal waters. Placing the cell center offshore does not remove nearby land effects or resolve coastal winds.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the candidate as research evidence only. Defer to the separate return experiment for replacement decisions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-offshore-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-offshore-20261229.json)
