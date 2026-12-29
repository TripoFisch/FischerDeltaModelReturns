# What do repeated field measurements represent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-identity-20261229.html) · Field survey identity · 2026-12-29 · completed

A timestamp can conceal several named channels in one USGS measurement.

## Question

The earlier section audit found 21 conflicting site and time keys and many more visits with multiple rows. Are the repetitions independent channels, different measurements in the same visit, or repeated readings at one section?

## Method

Reconstruct station, visit, measurement number, observation time, channel identifier and agency row identity from the exact archived source. Resolve unit conversions as in the prior adapter. Count missing fields, reused identifiers and repetitions for each nested identity, signs and ordering conflicts. Summarize both within-visit and within-measurement spans. Distinguish repeated names, distinct names and unlabeled channels. Do not infer totals just from row counts.

## Measured

Preserve all 2,066 original rows. Make no destructive collapse or unverified addition of apparent partial channels. Require source hashes to match prior receipts and never publish private notes, raw documents or an unreviewed agency comment.

## Results

Of 2,066 features in 1,623 visits, the 2,036 measurement numbers within visits match the 2,036 distinct station times. All identifiers and channel names are present.

Twenty-one measurements contain 51 rows, with 14 pairs, five trios and two groups of four distinct named channels. Eleven vary in survey offset, and one has flows in both directions.

## Physics

The multiplicity matters physically. It could represent a divided section or several flow paths. The names alone do not establish an additive total.

## Prediction

The identity check uses field records without fitting an estimator.

## Decision

Preserve every source feature and seek an independent discharge total on the exact measurement before combining components.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-identity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-identity-20261229.json)
