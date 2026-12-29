# Can a pressure disturbance moving up the shelf explain coastal residual error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-pressure-wave-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Transporting the pressure departure poleward modestly helped in 2021. The result was too small to distinguish that mechanism from a faster local pressure response.

## Question

Does transporting a departure from local inverse-barometer equilibrium help the tide compared with local pressure relaxation alone?

## Method

Use the archived 00 UTC forecast pressure fields only, with no extra data collection. At 35° to 39° N sample every half degree along a coarse offshore line through longitudes 121°W, 121°W, 121.5°W, 122°W, 122.5°W, 123°W, 123°W, 123.5°W and 124°W respectively. Keep a poleward ordering and use UTM segment lengths. Grid cells can straddle land and water. Use this solely to sample synoptic air pressure.

Let z be inverse-barometer equilibrium height, h the response and r their difference h minus z. Advance r by one hour using transport along the shelf at 3 m/s, the change in z and a 24-hour relaxation. Semi-Lagrangian interpolation evaluates the earlier departure between the two neighboring offshore points. The southern endpoint retains its local pressure response. At zero speed require equality with the previous 24-hour response. Initialize all points at the same last recorded sea-level pressure at San Francisco relative to the earlier three-day mean. Apply the same seven-day lead weight after calculating h. Use the resulting correction at 38° N for all seven Bay levels. Compare the reverse transport direction as a falsification control and a 1.5 m/s speed alternative. Keep local relaxation with a shorter six-hour delay as an additional non-propagating alternative.

## Measured

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

On the 14 fixed dates, require 90% of the exact hourly targets per station per band. Report errors for all 14 days, hours 1–48, days 3–7, week two and day 14, plus daily results and start-deletion sensitivity. Use station-equal RMSE over common eligible launches per site, MAE and signed bias in metres. The primary panel requires at least four starts per station in every band, with an additional simultaneous-gauge comparison. Keep data-poor sites visible. A successful pressure replication requires at least 1% lower 14-day and week-two station-mean RMSE than the weighted 24-hour pressure response, no increase during hours 1–48 or day 14, no station deterioration over 5% in any band, and some improvement over 14 days with each single launch removed. The improvement must stay positive on delayed inputs and all finite targets. No new pressure coefficient may be fitted to 2021 observations.

A direction claim also requires that the poleward case improve more than the reverse case over 14 days. The test concerns sensitivity to propagation and cannot validate a physical wave speed.

## Results

The original weighted tide averaged 6.341 cm over two weeks. Forward, reverse and half-speed transport gave 6.306, 6.361 and 6.321 cm respectively. Week two improved by only 0.18% in the forward trial.

A six-hour local relaxation gave 6.296 cm and the best first-48-hour result among these four challenges. Zero speed reproduces the original local 24-hour update.

Three original air samples center on mapped land, so these segments cannot be interpreted as a continuous ocean wave route.

## Physics

The equation passes the stationary limit. Leading reverse propagation is consistent with directionality, but the local alternative and coastline prevent a physical conclusion.

## Prediction

The 0.55% overall gain missed both the whole-period and week-two targets.

## Decision

Do not replace the local pressure model. Keep the separately tested offshore routes as the geographic control.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

This first-order linear transport equation is a reduced hypothesis. It neglects coastal depth changes, lateral current structure and wind. Reconstructing atmospheric forcing at nine forecast cells cannot establish propagation of a measured ocean wave.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not replace the local pressure model. Keep the separately tested offshore routes as the geographic control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-pressure-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-pressure-wave-20261229.json)
