# Does a separate field record support the lack of reversals at Sutter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-meter-coverage-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The archived discharge matches the later event feed exactly at 6,948 shared quarters. A separate tidal filter and one-hour clock shifts do not explain the missing reversals.

## Question

Could the muted Sutter tide reflect a station mix-up, missing negative readings, a filter or a partly independent velocity measurement?

## Method

Use the exact September 3, October 3 and November 2 starts and 14-day post-issue clocks of the prior public discharge checkpoint, no extra verification days. Begin with agency station location, equipment and public parameter metadata. Compare source and operator identities. Check original unit, sign, gap handling and flags. Do not infer an independent observation from two URLs or names. Check Steamboat alongside Sutter.

Use anonymous public USGS and CDEC metadata and already open CDEC station series. Only if the sites, parameters and historical clocks are confirmed, collect specific signed discharge or velocity and stage series over these same previously opened station windows. No credentials. Do not request new benchmark periods, change records, fit model parameters or post raw station data. Keep scripts, hashes and aggregate results.

Count common timestamps, coverage, upstream readings, amplitude, signed differences, resolution and thresholds. Test ±1 hour diagnostic lag on common support only, no retiming. Without distinct evidence, retain uncertainty. Distinguish cross-publication agreement from independent calibration and do not reject any gauge on an imperfect model fit.

## Measured

Source names, location offsets, series and unit compatibility, matched counts, sign and clock agreement, missing or undocumented support.

## Results

The state catalog identifies Reclamation as the operator for 2026. The filtered hourly flow is sensor 327. The archive and new comparison use event sensor 20. The historical station crosswalk cannot establish a separate observation.

At Sutter, no discharge or velocity was negative on 3,934 paired quarters. At Steamboat, 647 of 3,014 discharges and 588 velocities were negative. No strong signs conflicted within a station. Velocity and flow may share the same instrument.

Zero-lag RMS was zero for every comparison between the two publication snapshots. Shifting one hour either way produced 8.90 to 12.18 m³/s RMS at Sutter and 35.68 to 39.24 at Steamboat. The new date-only pages omitted 16 trailing readings across both sites. No archive entries changed.

Current station listings differ by about 183 and 42 m from the mapped Sutter and Steamboat points. This merits a spatial check before changing the sampling point.

## Physics

Flow reversals survive the unit conversion at Steamboat. The Sutter signal remains downstream in both quantities, which is consistent with a hydraulic difference or a shared measurement effect.

## Prediction

These retrospective records are useful for diagnosing the tide. They do not demonstrate an issued forecast or an independent model victory.

## Decision

Keep the signs and timestamps intact. Use the published velocity and stage to test the response. Check the difference between listed locations without assuming that a meter moved.

## Limitations

Provisional field data and shared instruments do not demonstrate independent section-wide truth. No new operational model change.

## Reproduction

Follow tools/validation/sutter_meter_coverage_20261230/README.md. Check the input digests before interpreting any new publication.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified operator metadata, the raw event channels, time offsets, flags, support and exact overlap on all three development windows.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-meter-coverage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-meter-coverage-20261230.json)
