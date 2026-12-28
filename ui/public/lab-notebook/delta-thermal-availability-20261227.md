# Can we test a weather-driven temperature forecast in the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-availability-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

The current weather store cannot recreate a fair two-week temperature test at any of 17 completed starts.

## Question

Which thermometers and forecasts can we reconstruct as they were known at the start of each day?

## Method

Check the six configured study sites, five inflow thermometers and the Delta weather inputs at 31 daily starts. Apply both measurement and receipt cutoffs. Exclude Martinez.

## Measured

Hourly support, contiguous forecast lead, eligible gauges and starts with a full two weeks elapsed.

## Results

The current weather store cannot recreate a fair two-week temperature test at any of 17 completed starts.

At 31 daily origins, no intact set of four hourly forecast variables could be verified as received on time. Data are replaced during later updates.

At Old River 19 starts had recent readings with receipt times in place. Ignoring write times would count 30. The other five gauges had no fully verified starts, despite 17 to 30 each by measurement time alone.

## Physics

Six study gauges and five inflow sites were checked. One missing receipt does not imply that a thermometer was offline.

## Prediction

Forecast error cannot be estimated from these overwritten inputs.

## Decision

Use an independent, time-stamped snapshot for a new prospective experiment.

## Limitations

The query cutoff was 08:00 UTC. This inventory concerns the runner’s stored versions only. Martinez was excluded.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Input snapshots stay private.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new thermal results.
- 2026-12-27 · Results checked on 27 December UTC. Use an independent, time-stamped snapshot for a new prospective experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-availability-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-availability-20261227.json)
