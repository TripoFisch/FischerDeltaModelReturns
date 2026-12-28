# How much older thermometer history can we prove arrived in time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-received-20261227.html) · Forecast verification · 2026-12-27 · completed

The first archive supplied no temperature records, so no start could pass the receipt-time check.

## Question

Can these historical windows support a strict as-of test at any of the twelve thermometers?

## Method

At every start in the two seasonal temperature comparisons restrict training to observations with positive fetched_at no later than that start. Require 75% of the 168 prior hours and recency within two hours after filtering. Inspect counts and any corresponding paired scores without changing the target dates.

## Measured

Report the number of site-start pairs passing both observation-time and receipt-time gates. Require the same site and event counts before drawing any prediction conclusion. Absence of evidence does not imply absence of historical readings.

## Results

The first archive supplied no temperature records, so no start could pass the receipt-time check.

All 53 source files matched the preserved manifest before and after extraction.

## Physics

This is a data limitation.

## Prediction

No predictive test was possible on this archive.

## Decision

Keep the empty result and evaluate the separately registered storm archive.

## Limitations

The archive was prepared for salinity. Missing records here cannot establish whether the thermometers were operating.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the empty result and evaluate the separately registered storm archive.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-received-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-received-20261227.json)
