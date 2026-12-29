# Can the same field visit include more than one actual discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-matching-20261229.html) · USGS visit-level accounting · 2026-12-29 · completed

Every measured channel group links to one field discharge by station, visit and exact time.

## Question

Are the visit code, station, measured time and published measurement number interchangeable?

## Method

Keep all channel features and group only by station, visit, measurement number and exact time. Compare to physical field readings by station, visit and timestamp without using the measured value. Report exact unique links, multiply eligible ties, lost visit matches, and no time support. Test a one-to-one nearest alternate at 15 minutes and 60 minutes in the same visit only. Preserve ties. Apply the same linkage to stage.

## Measured

No missing counterpart, time ambiguity, private field, mixed units, shared visit or postdated revision can be assumed to add independent support. Preserve every conflicting record and separate summaries by station and visit. Require a unique matched station, field visit and exact time for the primary comparison. Allow one-to-one same-visit tolerance checks separately. No change to production without fresh physical evidence.

## Results

The 1,623 channel visits contain 2,036 discharge groups. Some visits include as many as 16 discharge measurements. All groups link exactly, including the 21 with several channels.

Height links exist for 1,965 groups. Sixty-eight lack a corresponding visit height. Three have only a height closer to another measure. Expanding time tolerance to 15 or 60 minutes recovers none.

## Physics

Water levels and discharge can change during a visit. Requiring independent identifiers and measured time prevents one reading from representing the entire visit.

## Prediction

This establishes an observation linkage for a geometry diagnosis. It cannot establish tomorrow's discharge.

## Decision

Retain exact clock matching and carry unmatched height readings separately.

## Limitations

Start from 2,066 previously archived USGS channel components at 30 stations with data for 2017–24. Query companion public field measurements only at these stations and only for the same eight years. Never open 2025, newer visits or reserved continuous gauges. Respect the shared anonymous request schedule and stop on rate limits. Distinguish direct channel readings, rating-derived quantities and dependent agency summaries. Keep raw responses private. No model or store edits.

The agency's river total may come from the same measured components and the field record can be revised. Supplied discharge and stage test the shape relations only. The operating store, model and forecasts remain unchanged.

## Reproduction

Use the offline replay in reproduce.md with both original input sets, then compare every regenerated file with evaluated.json.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-visits-matching-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-visits-matching-20261229.json)
