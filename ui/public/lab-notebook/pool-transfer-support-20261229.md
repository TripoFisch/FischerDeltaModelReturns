# Can the same two Feather River loggers support independent historical tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-support-20261229.html) · Independent water quality test · 2026-12-29 · completed

CDEC listed both sensors from 2017, but all six registered earlier-period requests returned empty public records.

## Question

Do both stations report temperature and oxygen under the same identifiers during earlier periods?

## Method

Before scoring, validate each sensor, unit, raw timestamp, repeated value, flags, layout and coverage. Keep raw oxygen and temperature support distinct from the accepted pairs. Preserve abrupt joint zeros separately. Verify launch eligibility before opening any transfer results. Test query boundaries, conflicts and shifted clock sensitivity.

## Measured

No credit where a meter, time, observation unit or target is missing. Preserve low observations without automatically inferring an event or fault.

## Results

Between August 2 and October 22 in 2021 and 2023 all six HTTP 200 responses contained only a four-byte empty JSON array and line endings. The queries used the same sensors and duration as the later successful requests.

There were zero eligible starts out of 64 in each year at both the primary and shifted issue times. Neither station had a raw sample to check for units, flags or timing.

## Physics

A record of instrument installation cannot by itself establish continuity of a measured series.

## Prediction

No assay of forecast or competitor accuracy is possible at either site from these responses.

## Decision

Retain all six source receipts and seek an independent period without replacing the missing record.

## Limitations

Thermalito Diversion Pool on the Feather River. At WQ4 compare 336 hourly reconstructions with later CDEC WQ4 readings using only WQ4 and upstream WQ5 history available by timestamp. Two unseen transfer periods, August 2 to October 22 in 2021 and 2023. Start daily at 08 UTC for 64 days from August 5. Require the earlier 48 hourly pairs at both sites. Methods were developed on later years, so this reverse-time test cannot establish contemporaneous issuance. No competitor without an issue-matched site and quantity. Never use 2025.

Both calendar windows were empty at the two requested CDEC stations. The pre-existing 2024 and 2026 records cannot substitute for an independent test. No matched external product was established.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to verify the original source archive, computation and empty-support checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-transfer-support-20261229.json)
