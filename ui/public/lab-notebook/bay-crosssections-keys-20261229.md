# Does a repeated timestamp collapse distinct physical measurements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-keys-20261229.html) · Field hydraulics · 2026-12-29 · completed

Reversing the order of simultaneous USGS rows changed 21 stored measurements.

## Question

The channel store uses agency, station and time as the unique key. Do multiple measurement rows at one visit or timestamp overwrite one another?

## Method

Replay each bounded archive with the existing USGS adapter and an in-memory Store using only a cached response client. Compare forward and reverse row order. Preserve field visit identity, measurement number, time and counts. Distinguish identical values and conflicts in flow, width, area and velocity. Keep a second analysis on unique visit and time rows. Do not treat a side-channel discharge as the total river.

## Measured

Require order-invariant clean records before treating a visit as unambiguous. Retain overwritten and unsupported cases. No edits to the source cache, adapter or production database.

## Results

The adapter accepted 2,066 rows. The time-keyed store kept 2,036. All 21 repeated timestamp groups contained disagreements and reversed to a different stored value.

There were 1,623 distinct site visits. Only 1,403 positive complete measurements also had an unambiguous timestamp and visit identity. Freeport contributed 325 rows from 51 visits and only three positive unique rows.

## Physics

A timestamp can identify more than one physical measurement. A repeated visit can also contain distinct observations. Averaging or summing them without knowing their roles would be unsafe.

## Prediction

Selection by arrival order is unstable. The unique-visit sensitivity changes station support and cannot establish which reading is right.

## Decision

Investigate the agency's channel and visit identities. Preserve original measurements and do not alter the store from these counts.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-keys-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-keys-20261229.json)
