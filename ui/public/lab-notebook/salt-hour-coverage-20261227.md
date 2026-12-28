# Can hourly salt gauges contribute without giving dense gauges more weight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-hour-coverage-20261227.html) · Delta salinity · 2026-12-27 · completed

Equal hourly weights let 17 gauges contribute instead of eight. Overall withheld daily mean absolute error fell from 747.5 to 730.6 µS/cm.

## Question

The current initializer measures each gauge against the combined observation clock. Does dividing the same tidal day into equal hourly intervals remove dependence on the reporting rate of unrelated stations?

## Method

Trial only. Within each of the preceding 25 right-closed hours, average model and observations at the exact common times for each individual gauge. Weight each occupied hour equally. Require the existing minimum coverage fraction of the full 25 hours. Preserve station placement, simultaneous measurement matching, error covariance, innovation limits and observation cutoff. Check dense, sparse, clustered, missing and staggered readings. Apply once at issue to the same November 19 12 UTC storm as the previous audit.

## Measured

Compare against the archived free branch, original initialized solver and supported six-hour hold on identical daily means. Count used stations, station-day MAE and bias for all eight withheld sites with missing support explicit, lead groups 1–2, 3–5, 6–10, 11–14 and partial last day. Check EC-volume closure and hash identity of the unmodified water, free solver and input observations.

## Results

Equal hourly weights let 17 gauges contribute instead of eight. Overall withheld daily mean absolute error fell from 747.5 to 730.6 µS/cm.

Collinsville, days 1–2 and days 11–14 worsened. None of the measured sites or registered lead groups crossed the five percent regression threshold.

## Physics

Independent hourly support prevents the reporting frequency of an unrelated gauge from excluding a valid tidal cycle. The analysis-adjusted conductivity-volume balance closed within 0.0000024 percent.

## Prediction

Same unmodified water and observations, identical free branch and 58 scored withheld station-days. The initialization still loses to holding steady late.

## Decision

Keep the trial available for independent tests. Leave operational settings unchanged.

## Limitations

This is one previously seen storm. Five of eight withheld sites reported enough samples. Equal hours can still miss parts of the tide.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the trial available for independent tests. Leave operational settings unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-hour-coverage-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-hour-coverage-20261227.json)
