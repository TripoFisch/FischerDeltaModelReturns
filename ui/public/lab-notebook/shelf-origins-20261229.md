# Do earlier coastal archives support a separate weather test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-origins-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Fourteen non-overlapping two-week launches in 2021 have complete, dated forecast pressure. Nine stations have 14 qualifying histories and Richmond has 13.

## Question

Can we verify availability, unit and issue clocks on an earlier season without touching any protected periods?

## Method

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

Use a separate archive, no more than 105 MB of GEFS field and index responses. Make sequential requests with bounded retries, stop on a source rate limit and preserve every discrepancy. Check three spatial comparators in California at Arena Cove (9416841), Monterey (9413450) and Port San Luis (9412110). Preserve observed scatter, original flags and all missing hours. A dated harmonic product is not proof of a forecast issue.

## Measured

Report coverage, exact UTC overlap and weather availability before looking at forecast errors. Keep a source receipt with each body digest. Preserve unsupported locations. If weather timing fails, withhold the forcing instead of silently switching to another cycle. A calendar with fewer than four usable weather starts is inconclusive.

## Results

All ten stations have at least 8,384 of 8,688 usable hours in the earlier annual fit. Richmond on January 5 had 12 of 72 usable recent readings and could not initialize.

Every GEFS control cycle supplied 30 required surface-pressure fields with the correct reference date, lead, units and archived clock. The latest of the 840 pressure and index timestamps was at least 149 minutes before launch.

All 14 local pressure histories worked at each of the four barometers. The archived data do not establish when a particular user could have received every gauge reading.

## Physics

The atmospheric pressure and time references are compatible with a prelaunch forcing test. Tide-gauge reference levels remain site-specific.

## Prediction

This check establishes data availability. It scores no forecast.

## Decision

Retain this separate season for the registered Bay, coastal and weather comparisons.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain this separate season for the registered Bay, coastal and weather comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-origins-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-origins-20261229.json)
