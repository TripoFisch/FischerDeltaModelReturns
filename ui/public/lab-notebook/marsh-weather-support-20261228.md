# Do we have weather for the missed marsh cooling?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-weather-support-20261228.html) · Biological sidecar and ecological modifiers · 2026-12-28 · completed

Rush Ranch has measured air temperatures for the full history and future of all 25 starts. None of the regional weather forecast records was issued early enough.

## Question

Can the archive support an issue-time test of the weather influence at the two Mallard stations?

## Method

Check the existing nov19-frozen gauges.sqlite file with its original database digest before and after reading. Select only configured regional weather sites SFXC1, KSUU and USW00023202, plus configured MTR 116,114 forecast metadata. Restrict datetimes from April 1 at 07 UTC through December 3 2026 at 08 UTC. Record identifiers, units, flags, first and last timestamps, support and receipt coverage. Keep unflagged observed air temperature in °C with time and receipt only. Inventory table names and clock columns for archived local weather forecasts. No queries of other stores or operational forecast ledgers.

## Measured

Report complete or missing issue coverage on the unchanged 25 starts and dates for the two reserve stations. Require 18 occupied hours per day. Distinguish a record with a historical observation timestamp from a genuine forecast issued before the start. A second-stage weather test must have a separate plan.

## Results

Rush Ranch has measured air temperatures for the full history and future of all 25 starts. None of the regional weather forecast records was issued early enough.

Neither nearby airport source covered both periods for a single start. No complete prior period could be verified by receipt times.

## Physics

Measured local air supports a heat response diagnostic.

## Prediction

The historical archive cannot substantiate a matched air forecast.

## Decision

Use future observed air only in an explicitly labeled hindcast.

## Limitations

The archive may have replaced earlier updates. This says nothing about when the original provider published them.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Use future observed air only in an explicitly labeled hindcast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-weather-support-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-weather-support-20261228.json)
