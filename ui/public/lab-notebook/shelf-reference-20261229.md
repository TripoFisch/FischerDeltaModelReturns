# How much of the apparent tide advantage comes from having a recent observation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-reference-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Against a published harmonic with the same recent-level offset and the same weather, the local tide won five Bay gauges and lost two. The outside coast favored the adjusted harmonic in two of three comparisons.

## Question

Does the pressure-adjusted local tide outperform a published tide given the same causal adjustment?

## Method

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Compare CO-OPS harmonic predictions at exact station times against both their original values and a version given the same trailing 72-hour correction as our fitted tide. Add the identical atmospheric correction to this adjusted external tide as a third comparison. Keep holding the latest finite earlier observation as another baseline and the 15-term Sturgeon tide from the original annual procedure as a development reference. Record absolute level and centered shape, daily winners and magnitude. A locally adjusted external harmonic is an experiment of ours. The original published prediction retains its source identity.

## Measured

On the 14 fixed dates, require 90% of the exact hourly targets per station per band. Report errors for all 14 days, hours 1–48, days 3–7, week two and day 14, plus daily results and start-deletion sensitivity. Use station-equal RMSE over common eligible launches per site, MAE and signed bias in metres. The primary panel requires at least four starts per station in every band, with an additional simultaneous-gauge comparison. Keep data-poor sites visible. A successful pressure replication requires at least 1% lower 14-day and week-two station-mean RMSE than the unaltered tide, no increase during hours 1–48 or day 14, no station deterioration over 5% in any band, and some improvement over 14 days with each single launch removed. The improvement must stay positive on delayed inputs and all finite targets. No new pressure coefficient may be fitted to 2021 observations.

For each reference, report matched station wins, ties, losses and raw RMSE changes. A lower mean score alone is insufficient to claim superiority across stations. A published harmonic is compared as a product at a stated time, with no claim of beating an archived operational surge model.

## Results

Over 14 days the Bay’s unadjusted published tide, published tide with recent correction and equally pressure-adjusted published tide missed by 8.47, 7.25 and 6.61 cm. The local tide plus weather missed by 6.34 cm.

The adjusted published tide was closer at San Francisco and Point Reyes in the Bay panel, and Arena Cove and Monterey outside it. Over the first 48 hours it also did better at Richmond.

At all ten stations the local tide with weather beat unadjusted harmonics, harmonics with only a recent offset and a held reading over 14 days.

## Physics

A recent observation can remove a local offset even when the underlying tidal curve is unchanged. Crediting that entire gain to improved propagation would overstate the mechanism.

## Prediction

The result depends on horizon and equal access to recent information. The harmonic reference is not an archived original forecast issue.

## Decision

Keep both the unchanged and equally adjusted tidal references. Use dated operational files for the model-to-model comparison.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep both the unchanged and equally adjusted tidal references. Use dated operational files for the model-to-model comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-reference-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-reference-20261229.json)
