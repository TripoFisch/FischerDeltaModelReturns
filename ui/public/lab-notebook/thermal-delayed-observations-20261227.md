# Could we recover late thermometer readings while preserving earlier forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-delayed-observations-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

A simulated daily check found 34 of 35 missing thermometer hours at a two-hour delay and 33 at six hours.

## Question

Would a small daily search recover delayed observations without overwriting records known at issue time?

## Method

Replay internal gaps for every requested USGS thermometer over 25 days. Check two reporting delays and overlapping writes in an isolated memory database.

## Measured

Additional eligible hours, total request windows and hours, missed versions, preservation of existing observations and snapshots.

## Results

A simulated daily check found 34 of 35 missing thermometer hours at a two-hour delay and 33 at six hours.

Both checks recovered every one of the 33 Portland readings. They needed 17 request windows in 25 days across 14 eligible sites. Three other sites lacked a unique thermometer.

Adding only absent times preserved both existing observations in a memory test. Replacing overlapping readings changed the time recorded against a previous value.

## Physics

This checks whether temperature versions could fill a data gap. The archive cannot reconstruct original publication times.

## Prediction

No issued forecast or forecast error changed. Measurement verification and future model inputs could benefit.

## Decision

Allow a future read-only evaluation. Leave automatic repairs off. No production data were written.

## Limitations

Existing gaps are known retrospectively. Actual query counts and delivery times can differ. The data cannot show which missed readings would have changed a published issue.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new study results. Prior evidence is listed in the attached plan.
- 2026-12-27 · Results checked on 27 December UTC. Allow a future read-only evaluation. Leave automatic repairs off. No production data were written.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-delayed-observations-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-delayed-observations-20261227.json)
