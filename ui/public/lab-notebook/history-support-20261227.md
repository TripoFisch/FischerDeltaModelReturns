# Why do four regional reports lack daily station history?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/history-support-20261227.html) · Forecast verification · 2026-12-27 · completed

The local scorer now recovers missed tidal forecasts only when a retained field matches its publication receipt. A controlled test recovered one missed issue and two later readings. A second pass added nothing.

## Question

Is valid station evidence missing in storage, the scoring step or the browser?

## Method

Follow actual publication, observation matching and rendering across all nine regions. Compare the four missing browser histories with working cases.

## Measured

Distinct stations and real day pairs by quantity, issue and target. Check lead, units, missingness, provenance and duplicates.

## Results

The local scorer now recovers missed tidal forecasts only when a retained field matches its publication receipt. A controlled test recovered one missed issue and two later readings. A second pass added nothing.

Four regions use the separate tidal ledger. The browser tests covered three Bosporus gauges, three Mississippi–Atchafalaya gauges, one in Humboldt Bay and one in Venice. The other five regions retain their existing forecast history path.

Daily rows group matched measurements by UTC target day, with signed bias, root mean square error, quantity, lead band and sample count. They identify partial boundary days. The scorer uses the latest of the field clock, model clock and publication evidence. A rotated snapshot without an exact matching token was rejected.

The browser read the synthetic history and rejected an inconsistent count. Unit tests checked site, units, lead, duplicate capture and cutoff.

## Physics

Recovery changes the set of verifiable forecasts only. It preserves the distinction between independent checks and stations used by the model.

## Prediction

No additional real forecast days are claimed. The corresponding production databases were unavailable locally. Neither replays nor stale, unproved snapshots can supply missing issued history.

## Decision

Retain the proof checks and daily history locally. Measure how many valid issues are actually recoverable on the next deployment.

## Limitations

Recovery needs both saved fields and receipts. Deleted issues without that evidence remain gaps. A day marked partial describes the cutoff window and cannot certify continuous gauge coverage.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the proof checks and daily history locally. Measure how many valid issues are actually recoverable on the next deployment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/history-support-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/history-support-20261227.json)
