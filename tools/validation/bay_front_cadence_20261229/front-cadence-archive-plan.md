# Can we test the salt forecasts against older measurements?

Are the instruments, clocks, quality and earlier data sufficient for an honest quarter-hour comparison across 2017 and 2018?

## Method

Recover only the 36 prior CDEC conductivity snapshots for the April and September 2017 and 2018 starts. Use the nine exact station groups per date, 43 gauge identifiers and sensor 100. Verify publication fingerprints and counts before parsing. Reject ambiguous duplicates, unsupported units and dates. Preserve the flag counts. Compare strictly positive, unflagged values as the primary mask against the original positive-value mask including flagged observations as a sensitivity. No target interpolation.

Prepare separate launch and verification arrays per issue. Each launch has 15 preceding days plus the issue quarter hour, and 14 days of verification beginning one quarter hour later. Use 7-day fit windows and another earlier 7-day window for controls, with at most one day of simulated reporting delay. Record all training and target clocks, publication information where available and earlier targets legitimately reused as history. Verify content digests before use. Block access to verification files and raw records during prediction. Fit only after staging is complete.

Daily and weekly lead summaries use the same observations for every within-group comparison. Require 24 target readings at minimum and compare the stricter requirement of at least 90% of all expected readings with 80% of distinct hours as a separate support check. Compare all issues, grouped years, earlier and later windows, Port Chicago and the earlier seven-site subset.

## Criteria

Any timing uncertainty limits this to a retrospective point forecast test. Only retain results where the stated input and scoring masks hold.

Stop on a digest, station, clock, unit or support mismatch. Preserve adverse changes, missing records and excluded gauges. Freeze controls and candidate formulas before looking at outcomes. No choice of a production method from these tests. There is no 2017–18 QUAL or Sturgeon hydraulic run available here. Keep all comparisons separate from the earlier 2026 conditional replays.

## Calendar and limits

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

The CDEC labels and later archived values carry no guarantee of the actual publication lag. A complete hourly site may have only a quarter of the expected quarter-hour readings.
