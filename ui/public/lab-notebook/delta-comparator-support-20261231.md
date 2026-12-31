# Can the Delta comparisons survive a missing baseline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-comparator-support-20261231.html) · Forecast verification · 2026-12-31 · completed

Losing a single last-reading snapshot used to block the entire Delta comparison. The supported DSM2 results now remain available when that snapshot is missing.

## Question

Does a missing last-observation record discard valid Sturgeon and DSM2 pairs?

## Method

Remove selected comparator series only in a diagnostic copy. Require every available paired error and count to survive.

Check empty cohorts and malformed day sets separately.

## Measured

Availability, matched pairs, station counts and numerical identity of supported results.

## Results

The 31 December verification archive reproduced all numeric values for 28,209 matched forecasts, 42 daily quantity summaries and 420 station-day rows. The earlier JSON kept station names and DSM2 errors in its separate CSV. We matched station IDs because two extracts used different spellings of some names.

Withholding one flow baseline retained all 4,693 DSM2 pairs at five gauges and showed the hold comparison at four. Withholding all salinity baselines kept 1,888 salinity pairs at both sites with no hold result.

Withholding all DSM2 conductivity matches left 28 daily flow and salinity summaries. No comparable cohort gave three unavailable quantities. A duplicate or a broken 14-day series still failed. Four constructed cases passed.

## Physics

No change to water movement or chemistry.

## Prediction

A missing comparison gives no evidence about accuracy.

## Decision

Keep the direct DSM2 sample independent of persistence availability. Report unavailable quantities without creating wins, scores or zeros. An invalid reference or ambiguous series still blocks the comparison.

## Limitations

The withheld-series scenarios are synthetic. They test evidence handling, not a new forecast.

## Reproduction

Use audit_support.py STORE NEW_RESULT with the archived verification snapshot at the repository root. Repeat with --prior to run the frozen original summary. Both use the same matched forecasts.

The initial report originally separated station names and DSM2 errors into stations.csv. Rejoin them by stable identifier and day before comparing numerical results.

## Record history

- 2026-12-31 · Registered the controlled exclusions and acceptance tests.
- 2026-12-31 · Verified matched counts, every numerical value and both rejected malformed cohorts. No original forecast or gauge value was edited.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-comparator-support-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-comparator-support-20261231.json)
