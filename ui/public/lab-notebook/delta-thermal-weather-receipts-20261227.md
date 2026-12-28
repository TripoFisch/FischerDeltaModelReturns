# Can this storm support a fair weather-driven prediction test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-weather-receipts-20261227.html) · Forecast verification · 2026-12-27 · completed

None of the 13 historical starts could verify timely receipt of all four weather fields, even for day one.

## Question

Is there proof of receipt of the weather and water inputs needed to forecast the November cooling?

## Method

Using only nov19-frozen/gauges.sqlite, inspect timestamp and fetched_at counts for the four weather forecasts at MTR 116,114 in the current configuration and for the six water inputs and two bridge thermometers. Include 19 November 2026 at 12 UTC and daily issues with a full day of later target readings through 3 December 08 UTC. Do not retrieve or evaluate values from later forecast issues.

## Measured

Count the first 24, 72 and 168 hourly weather targets evidenced by issue time and how many stations have at least 20 prior populated hours in the previous 25 with the last reading no older than two hours. Record both time-only availability and receipt-supported availability.

## Results

None of the 13 historical starts could verify timely receipt of all four weather fields, even for day one.

Seven starts appeared complete by target time alone. Six had enough timely water readings at four inputs.

## Physics

This checks the forecast archive and its timestamps.

## Prediction

A valid target time cannot establish that weather was available when a run began.

## Decision

Exclude weather that cannot be tied to the issue.

## Limitations

Overwritten records cannot tell us whether the provider issued forecasts.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Exclude weather that cannot be tied to the issue.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-weather-receipts-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-weather-receipts-20261227.json)
