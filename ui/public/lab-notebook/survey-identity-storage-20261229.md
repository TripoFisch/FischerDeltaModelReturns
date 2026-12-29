# Can the original channel store preserve every source identity without inventing a composite river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-storage-20261229.html) · Field survey identity · 2026-12-29 · completed

A research store can recover all 2,066 source rows without an arbitrary tie choice.

## Question

When two USGS observations have the same timestamp and disagree, the existing time-keyed storage is order dependent. Can a separate research design retain them exactly while providing a backward-reading policy?

## Method

Exercise an isolated in-memory SQLite table only, keyed by agency feature identity and station. Preserve visit, number, time and all original measurement properties. Verify repeated ingestion and reversal invariance, distinguish future-event and later-revision filtering and reject ambiguous changes in duplicate identities. Compare time-keyed compatibility views retaining strictly unique timestamps, stable tie selection and a consensus median. Treat tie policies as sensitivity only and never sum discharges blindly. Do not edit a production database or schema.

## Measured

Require all original source features, deterministic full-fidelity retrieval by event time and separate revision chronology. Preserve every unambiguous legacy measurement. A deterministic tie choice is not automatically scientifically valid.

## Results

The isolated SQLite table recovered all features in both orders, was unchanged on repeated ingestion and rejected a conflicting revision. Restricting a compatibility view to unambiguous times retains 2,015 rows.

Identifier sorting changes 21 of 2,036 legacy choices. Median aggregation creates 18 combinations that were never observed. A 2024 event cutoff includes all rows but a simultaneous revision cutoff includes none.

## Physics

A feature is the lossless storage unit. Reconstructing an earlier observation is different from proving what was available then.

## Prediction

The isolated test cannot demonstrate predictive gain or historical operational availability.

## Decision

Keep the prototype for research. Require explicit revision handling and a scientific grouping rule before any storage migration.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-storage-20261229.json)
