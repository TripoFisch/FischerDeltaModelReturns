# What happens when a station reports once an hour?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-spacing-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Simulated hourly reporting preserved average error across all four clock offsets. The historical group contained no true hourly site meeting the test.

## Question

How much of a tide estimate survives the same hourly spacing that removed Mallard Island from a previous correction?

## Method

Sample the prelaunch seven-day records at each of four fixed quarter-hour offsets, retaining a different one every hour. Keep all available target measurements untouched. Require nonconstant data, at least 126 covered hours, a last reading no older than three hours, 20 of the last 25 hours occupied and no gap between readings over three hours in that closing period. Keep a dense reference requiring the earlier 75-of-100 rule.

Assess two alternatives to discarding a sparse record. Refit the earlier astronomical model directly at its sparse times or use only the observed upper and lower parts of the final day to re-center the repeating tide. Include the basic and compound tide forms, the most recent sparse reading and a 25-hour mean. Use all four phases on common stations and times and compare each to the corresponding dense reference. Include unmodified hourly observations if present.

Report the number of stations recovered from the dense rule, whether errors depend on which quarter hour is retained, and results at Port Chicago and Mallard. Keep every supported phase and compare days 1–5 separately.

## Measured

Hourly data are useful if they retain the comparison with a held value and stay close to original performance without selecting a favorable offset. Require genuine historical support before recommending operational use.

Stop on a digest, station, clock, unit or support mismatch. Preserve adverse changes, missing records and excluded gauges. Freeze controls and candidate formulas before looking at outcomes. No choice of a production method from these tests. There is no 2017–18 QUAL or Sturgeon hydraulic run available here. Keep all comparisons separate from the earlier 2026 conditional replays.

## Results

Of 282 original station starts, 273 met the 75-reading rule in the closing 25 hours and 272 supported all four hourly offsets. The four individual offsets qualified 273, 273, 273 and 274 cases. Only the second and fourth recovered a case missed by the dense rule, one each. None was recovered on every offset.

Across 272 common starts, the original direct tide with interactions averaged 310.39 µS/cm over the fortnight. Its hourly variants ranged from 310.09 to 311.23 and beat holding on 165 to 171 starts. Over the first five days the hourly range was 236.53 to 237.62 against the original 236.86. Using the midpoint of recent residuals gave 309.51 to 312.11 over fourteen days.

At Mallard Island the hourly estimates ranged from 1,330.86 to 1,361.98 against 1,348.76 at full resolution, with seven supported starts. At Port Chicago the range was 2,318.55 to 2,339.39 against 2,324.72, with five starts. No qualifying historical series had a median closing interval of 45 to 60 minutes.

## Physics

The simulated samples preserved one fixed minute of each hour and retained observed gaps. Actual telemetry can average an entire hour, shift timestamps or stop reporting during events.

## Prediction

Hourly sampling of these earlier quarter-hour reports changed case availability as well as error. It cannot validate the sparse Mallard Island interval that prompted this test.

## Decision

Keep every offset as a timing check and defer operational eligibility changes pending a genuine hourly series with known sampling semantics.

## Limitations

Deliberate decimation tests timing sensitivity. It is not a validation of a real meter outage or evidence that a given archive should be interpolated.

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep every offset as a timing check and defer operational eligibility changes pending a genuine hourly series with known sampling semantics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-spacing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/front-cadence-spacing-20261229.json)
