# Does forecast pressure still improve San Francisco Bay in an independent season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-barometer-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Observed water-level error fell from 7.08 to 6.34 cm across seven Bay stations over two weeks in 2021 using the existing forecast pressure rule.

## Question

Can the previously selected seven-day weight improve a new two-week tide prediction without changing any coefficient?

## Method

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Use the prior 56-line procedure with 2020 observations, not the later fit. Interpolate the forecast pressure to hourly targets. Apply the existing 24-hour exponential relaxation, initialized at the latest observed hourly pressure and referenced to its pre-launch three-day mean. Divide minus the change by 1,025 kg/m³ times 9.80665 m/s². Weight the resulting height by exp(−forecast days / 7). Preserve instantaneous response, 24-hour response at full weight, and a weight fading linearly to zero by day 14 as distinct alternatives.

## Measured

On the 14 fixed dates, require 90% of the exact hourly targets per station per band. Report errors for all 14 days, hours 1–48, days 3–7, week two and day 14, plus daily results and start-deletion sensitivity. Use station-equal RMSE over common eligible launches per site, MAE and signed bias in metres. The primary panel requires at least four starts per station in every band, with an additional simultaneous-gauge comparison. Keep data-poor sites visible. A successful pressure replication requires at least 1% lower 14-day and week-two station-mean RMSE than the unaltered tide, no increase during hours 1–48 or day 14, no station deterioration over 5% in any band, and some improvement over 14 days with each single launch removed. The improvement must stay positive on delayed inputs and all finite targets. No new pressure coefficient may be fitted to 2021 observations.

## Results

The seven-day pressure weight improved each station and 11 of 13 launches with all seven sites scored. The 14-day mean improved 10.5%. Week two improved 4.9% and the final day improved 2.6%.

The comparison survived removing any single launch, requiring simultaneous readings, using five-hour delays and including all finite targets. The held-reading baseline missed by 80.68 cm.

Full pressure achieved 5.94 cm on average but missed the simultaneous station test on day 14 at Point Reyes. No pressure strength was optimized on this year.

## Physics

This supports a lagged inverse-pressure response as a correction to a measured local tide. It cannot identify other equally coherent coastal processes.

## Prediction

The weighted correction passed the registered 2021 replication tests. These are historical station reconstructions with dated weather and no real-time service test.

## Decision

Retain the seven-day pressure weighting in research and require a prospective data-availability trial before any public use.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

The registered weather response is shared across the Bay. This approximation can miss local wind, surge and river effects. A 2021 result is independent of the 2023 and 2024 scores, but uses the same instrument network.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the seven-day pressure weighting in research and require a prospective data-availability trial before any public use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-barometer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-barometer-20261229.json)
