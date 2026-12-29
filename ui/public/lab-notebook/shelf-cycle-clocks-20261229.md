# What was already available when the Bay forecast began?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-cycle-clocks-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Every eligible observation history reached the exact intended cutoff. Excluding the 00 UTC pressure initialization had negligible effect on the 48-hour Bay comparison.

## Question

Do the timing limits and 48-hour results survive a separate check of raw pressure, station labels and nominal NOAA forecast clocks?

## Method

Use only forecast files for the same 09 UTC launch. Date, issued cycle, 0..48 h valid times, measurement type, vertical reference, geographic position and original file identity must be explicit. A later posting stamp leaves public first-availability uncertain. If fewer than four supported forecast launches remain, report no operational comparison. Never replace a missed cycle by updated fields or a nowcast.

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

This check follows the original 2021 scores. Independently scan raw six-minute and hourly source rows. Report the actual most recent valid time used for each station, pressure history coverage and forecast initiation, including pressure file updates for every lead. Recheck both archive clocks, native GRIB reference time and valid hour, the DAP2 clock error and NOAA model-start metadata. A model-start note need not equal public release. Retain the five-hour and two-hour histories. Estimate no reporting or station latency.

Match the original 48-hour forecast and centered score. Repeat with the most recent valid level held constant, with no pressure term, with the full unweighted 24-hour response and without using the initial GEFS field. In that last case use only the 12-hour pressure forecast for forecast hours 1 and 2, which fall 10 and 11 hours after GEFS initialization. For each method use the same earlier barometer and tide. A constant forecast has a flat centered shape. Also show absolute errors of the local methods on the same readings, keeping geoid SFBOFS out of the absolute comparison.

## Measured

The SFBOFS surface may use a different vertical reference. Compare first-48-hour shape RMSE after subtracting each series’ own mean over matched targets at each site and issue. Keep only station identifiers from the earlier seven-site list with coordinate separation within 500 m and plausible water support. Retain a sensitivity excluding Alameda if the straight measurement segment crosses dry land. Require 40 paired hours at the exact timestamps, at least four starts and equal station weighting. Compare the unchanged annual tide, pressure-adjusted tide and published harmonic on the same data. No claim of absolute water-level accuracy from a centered series.

Stop if any pressure index or weather field postdates the launch, if clocks do not agree, if predictions depend on later observations or if paired sample counts or primary scores change. Compare pooled matched station-hours, exclusions and the 14 independent launch dates. Deleting Redwood City and Alameda together must not change the sign for a geographically robust claim. Day 1 and day 2 remain distinct diagnostics, using 20 of 24 simultaneous timestamps per day.

## Results

The GEFS analysis belongs to the same 00 UTC cycle. All index and object stamps precede 06:31 UTC, ahead of the 09 UTC launch. Using only forecast leads from hour 12 gave 4.102 cm instead of 4.103 cm.

SFBOFS files say the model began at 09:33 or 09:34 on the named day. Their UTC time axis agrees with the nominal hours to 7.04 seconds. The separate model-start text does not certify its time zone or public issue time.

The five-hour history cutoff gives 4.14 versus 7.19 cm. Without Alameda and Redwood City, the original result is 3.93 versus 5.60 cm. Holding gives a 55.51 cm centered error. On the same data, absolute errors were 5.93 cm for the weighted research tide and 80.93 cm holding.

January 5 had 37 usable target hours at Point Reyes and insufficient earlier observations at Richmond. The 4,593 paired readings and scores matched the previous report.

## Physics

This verifies chronology, native timing precision and scoring support. It cannot certify when historical levels were posted or revised.

## Prediction

The centered result survives the timing challenges. Absolute water-level comparisons still exclude SFBOFS.

## Decision

Keep the nominal issue distinction and all unscored records with the benchmark.

## Limitations

An archive modification time does not prove that a particular consumer successfully downloaded a file. An hourly station report may be centered on a timestamp, and revisions are possible. The 48-hour comparison measures shape only. The added weather and deletion tests were chosen after seeing results.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the nominal issue distinction and all unscored records with the benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-cycle-clocks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-cycle-clocks-20261229.json)
