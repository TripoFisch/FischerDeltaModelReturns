# Can an earlier NOAA Bay forecast be compared on its own forecast hours?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-sfbofs-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

At all seven Bay stations the weighted reconstruction followed the observed 48-hour tide shape more closely than archived SFBOFS forecasts. Centered errors averaged 4.10 versus 7.19 cm.

## Question

Do NCEI station archives retain the exact issued SFBOFS forecast across the independent coastal season?

## Method

Check the public NCEI SFBOFS archive on the same 14 dates. Use the catalog to locate the time-specific station forecast. Request a bounded netCDF or DAP subset only, preferring just the clock, name, coordinates, datum and water levels. The cumulative source budget is 20 MB. Check catalog without loading model targets. Stop if the issue file, station identity or metadata cannot be recovered within the limit. Preserve missing and failed records. If needed, compare providers’ catalog coverage for the same dates.

Use only forecast files for the same 09 UTC launch. Date, issued cycle, 0..48 h valid times, measurement type, vertical reference, geographic position and original file identity must be explicit. A later posting stamp leaves public first-availability uncertain. If fewer than four supported forecast launches remain, report no operational comparison. Never replace a missed cycle by updated fields or a nowcast.

## Measured

Seven Bay levels use NOAA 9415020, 9414290, 9414750, 9414863, 9414523, 9415102 and 9415144 in the earlier order. Keep every gauge on its local MLLW reference, metres and UTC. Use unflagged hourly levels and explicitly retain other finite readings for a separate sensitivity. Require 85% of the 59 days, 20 of 25 hours and 58 of 72 hours of valid pre-launch readings for each station, using only records ending 1 hour before launch. Repeat at a 5-hour measurement cutoff. Fit the annual astronomical tide on 2020 stations with at least 85% valid readings using the earlier constituent-selection and condition-number rules. Keep the preceding 72-hour mean measured anomaly in the predictor. Do not overwrite the prediction at an outage.

The SFBOFS surface may use a different vertical reference. Compare first-48-hour shape RMSE after subtracting each series’ own mean over matched targets at each site and issue. Keep only station identifiers from the earlier seven-site list with coordinate separation within 500 m and plausible water support. Retain a sensitivity excluding Alameda if the straight measurement segment crosses dry land. Require 40 paired hours at the exact timestamps, at least four starts and equal station weighting. Compare the unchanged annual tide, pressure-adjusted tide and published harmonic on the same data. No claim of absolute water-level accuracy from a centered series.

## Results

NCEI supplied all 14 dated nominal 09 UTC forecast records. There were 4,593 paired hours over 96 station launches. The reconstruction won 12 of 13 starts with all gauges represented. SFBOFS did better on January 26.

Excluding the Alameda pair across mapped land leaves 4.19 versus 7.19 cm. Requiring simultaneous hours across all seven gives 4.14 versus 7.04 cm. Removing any one date retains the overall advantage.

The local tide without weather averaged 4.37 cm. The published harmonic averaged 4.72 cm. The forecast files use geoid heights and the observations use local mean lower low water. Removing paired means excludes absolute surge skill.

## Physics

Exact forecast identity, timing, gauge metadata and positive modeled depths support a comparison of changes in elevation. The geographic sensitivity protects against an ambiguous pier crossing.

## Prediction

The station replay led in this season. Actual agency forecasts and an observation-clock reconstruction are different kinds of evidence. A separate late-2024 comparison had losses at three sites.

## Decision

Retain the 2021 shape benchmark and its timing limits. Make no absolute, current or live-service claim.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

The experiment is bounded by public archived forecast metadata and connectivity. HTTP failures are not evidence that NOAA did not issue a forecast.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the 2021 shape benchmark and its timing limits. Make no absolute, current or live-service claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-sfbofs-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-sfbofs-20261229.json)
