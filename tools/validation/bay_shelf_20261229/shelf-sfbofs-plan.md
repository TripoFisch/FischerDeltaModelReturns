# Can an earlier NOAA Bay forecast be compared on its own forecast hours?

Do NCEI station archives retain the exact issued SFBOFS forecast across the independent coastal season?

## Design

Check the public NCEI SFBOFS archive on the same 14 dates. Use the catalog to locate the time-specific station forecast. Request a bounded netCDF or DAP subset only, preferring just the clock, name, coordinates, datum and water levels. The cumulative source budget is 20 MB. Check catalog without loading model targets. Stop if the issue file, station identity or metadata cannot be recovered within the limit. Preserve missing and failed records. If needed, compare providers’ catalog coverage for the same dates.

Use only forecast files for the same 09 UTC launch. Date, issued cycle, 0..48 h valid times, measurement type, vertical reference, geographic position and original file identity must be explicit. A later posting stamp leaves public first-availability uncertain. If fewer than four supported forecast launches remain, report no operational comparison. Never replace a missed cycle by updated fields or a nowcast.

## Evidence and decision

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

The SFBOFS surface may use a different vertical reference. Compare first-48-hour shape RMSE after subtracting each series’ own mean over matched targets at each site and issue. Keep only station identifiers from the earlier seven-site list with coordinate separation within 500 m and plausible water support. Retain a sensitivity excluding Alameda if the straight measurement segment crosses dry land. Require 40 paired hours at the exact timestamps, at least four starts and equal station weighting. Compare the unchanged annual tide, pressure-adjusted tide and published harmonic on the same data. No claim of absolute water-level accuracy from a centered series.

## Calendar and protection

New study alongside Sturgeon 2.1.3 (d4fb95ab) using public NOAA coastal water, tide and meteorological records. The fit uses January 1 through December 27, 2020, the same 362 daily blocks as the previous harmonic fit. The only test calendar is 09 UTC every 21 days from January 5 through October 5, 2021 inclusive. Score hours 1–336, ending October 19 or earlier. Use 59 days of history before each launch, including late 2020 when needed. No post-issue measurements enter the predictors. Use no records after October 2021, no C97 holdout windows, no regional Delta data or other protected observations. The years were chosen before any data access for this comparison. Lock the proposed numerical intervention before measuring its accuracy. Preserve all unavailable inputs and any diverging source identities.

Historical gauge timestamps cannot prove timely availability or exclude retrospective corrections. These are reconstructions with dated weather inputs where supported. Published NOAA tidal harmonics are a historical-reference product, with no evidence of their original issue vintage. The GEFS atmospheric control is a forcing, not a competing tide model. No claims of a live forecast or an improvement to model discharge. No deployment.

## Limits

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

The experiment is bounded by public archived forecast metadata and connectivity. HTTP failures are not evidence that NOAA did not issue a forecast.
