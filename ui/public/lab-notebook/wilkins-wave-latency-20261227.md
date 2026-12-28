# How much of the downstream warning survives late data?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wilkins-wave-latency-20261227.html) · Forecast verification · 2026-12-27 · completed

Wilkins kept a shorter-term advantage even with both gauges delayed by six hours.

## Question

Is there still useful warning at Wilkins if both gauges are late by one, three or six hours?

## Method

Repeat the two-site prediction and control with the last possible measurement time one, three and six hours before the nominal issue. Recompute wave times using only data available at that earlier anchor. Advance the signal to the actual future target including the missing time. No target data during the blind interval. Use common support across latency variants including immediate availability. Compare to holding the reading at each corresponding cutoff.

## Measured

For each delay require lower RMS and MAE over hours 1–6 and 1–12 than equally delayed holding in every supported archive. Check each lead group and flag RMS losses above five percent. Count errors when the signal is already exhausted at issue. Assume no measured latency distribution.

## Results

Wilkins kept a shorter-term advantage even with both gauges delayed by six hours.

For the first six future hours with that delay, RMS fell from 21.38 to 8.68 m³/s in April, 2.57 to 1.59 in May through October and 12.20 to 3.99 in the November archive. All delays beat the equally late hold on RMS and MAE over six and twelve hours.

No signal was already exhausted at issue. The worst pooled lead-group RMS loss was 1.64% including full-span checks.

## Physics

Late data consume part of the travel time. Only the unelapsed part gives advance warning.

## Prediction

The delays were imposed. Actual latency and later revisions could change these results.

## Decision

Preserve explicit cutoffs and the old observation as a matched control.

## Limitations

Starts six hours apart overlap. Records could have been revised after issue. These are historical measurement-time tests. No production forecast was changed or independently verified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Preserve explicit cutoffs and the old observation as a matched control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wilkins-wave-latency-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wilkins-wave-latency-20261227.json)
