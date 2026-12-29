# How many seasonal forecast checks are independent records?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-ledger-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

The original publishing code counted a paired check twice. The scores were preserved.

## Question

Does the publication step verify each two-site case exactly once instead of counting it as two distinct issue-level checks?

## Method

After computing the two frozen ledgers the reporting step stopped at its check-count assertion, before publishing any scores. It assumed two checks for each site pair. The checks field in seasonal_score.py is one dictionary per issue and stress, already combining both sites. Preserve both inputs, the failed assertion and the original report code.

Revise the output-only guard to require all four dates, each with exactly ten specified scenarios. Require two site records under each of those forty dictionaries. Verify the new report source against the frozen source with the sole change to the count assertion. Confirm the same 80 site records and every trace from the two seasonal summaries. Do not rerun any prediction or alter any exclusion.

## Measured

Require 40 jointly formed issue checks, 80 underlying thermometer windows and exact frozen input hashes. Report the number of valid pairs separately from available sites. Stop on a second mismatch.

## Results

The initial report stopped on its assertion of 80 checks. Four dates and ten scenarios give 40 paired checks, containing 80 thermometer windows.

The correction required those 40 paired checks, both station keys for every check, all dates and all scenarios. It verified that the reporting source differs by one assertion only.

The 1,240 traces and 40 eligible pairs in the published result match the original seasonal ledgers.

## Physics

This corrects the count of retained comparisons. No change to the heat calculation follows from it.

## Prediction

The repaired publication used the same existing forecast ledgers, without recomputing any predicted temperature.

## Decision

Use the corrected output guard, retain the original failure and count individual station windows separately.

## Limitations

An issue-level record is not an independent sample of weather or gauge accuracy. Four forecast starts and two locations still define the scope.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the corrected output guard, retain the original failure and count individual station windows separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-ledger-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-ledger-20261229.json)
