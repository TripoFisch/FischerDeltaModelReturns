# Can the North Sea feed stay current between nightly cycles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rhine-sea-refresh-20261227.html) · Coupling and restart · 2026-12-27 · completed

The previous nightly sea check could be older than the 13-hour warning even on a successful day. A ten-hour check on regional cycles leaves time for retries and preserves the last complete set during an outage.

## Question

Why can the hourly Rhine forecast reference an old sea field despite a successful nightly fetch?

## Method

Compare the configured nightly and hourly paths, cache and stale thresholds. Exercise ordinary and failed updates with a controlled provider clock.

## Measured

Age in hours, requested windows, publication times, retries and preservation of prior valid coverage.

## Results

The previous nightly sea check could be older than the 13-hour warning even on a successful day. A ten-hour check on regional cycles leaves time for retries and preserves the last complete set during an outage.

The starting report was 16 hours old. Previously the refresh threshold was 20 hours and the step ran nightly. The local driver now checks the receipt on each cycle and skips a recent complete set. The four required fields are currents, salinity, temperature and water level.

The tests covered an early skip, a due refresh, an invalid clock, a partial update, a retry and a short file. A partial result cannot replace the prior complete window. The conservative clock comes from the oldest selected forecast fetch, rounded down to the hour. Successful partial work is reused.

## Physics

This changes input freshness checks. An hourly check cannot make a provider produce a new forecast and cannot justify an altered flow.

## Prediction

No estimate of skill or actual current service age is available from the controlled clock test.

## Decision

Keep the bounded retry and time-axis checks locally. Verify a complete provider cycle and the next due check before declaring live freshness.

## Limitations

No live Copernicus request or operational schedule change was made. A provider outage or stalled publication can still trigger a warning. Windows tests used temporary directory junctions.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the bounded retry and time-axis checks locally. Verify a complete provider cycle and the next due check before declaring live freshness.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rhine-sea-refresh-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rhine-sea-refresh-20261227.json)
