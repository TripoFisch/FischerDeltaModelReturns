# Did the river forecast in the file match its advertised issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-issue-identity-20261231.html) · Forecast verification · 2026-12-31 · completed

All 353 stored California river forecast files matched their issue labels. None carried independent proof of first arrival. We added receipt checks for new archives and a stricter replay option, while preserving all 3,212,010 valid predictions.

## Question

Can a mislabeled or late river prediction enter an earlier reconstruction?

## Method

Use the frozen California Nevada River Forecast Center files in the Bay archive through December 31 00 UTC. Verify every available ZIP filename, its internal forecast issue and whether an independent receipt for the same bytes exists. Count unsupported clocks separately. Do not infer publication or first arrival from file modification dates. Preserve the source files unchanged.

Test whether the historical caller accepts a future internal forecast under an earlier archive name. Separately test live ingestion against an incorrect advertised label and verify whether the store and archive are altered. Exercise a genuine earlier file, a mislabeled later file, an issue received late, damaged bytes, an old archive with no receipt, and points with disjoint issue tags. Keep the actual forecast data and operational settings private.

Accept a change only if it refuses inconsistent labels before storage, prevents later or damaged predictions from entering an earlier replay, distinguishes reconstructions with missing proof from receipt-backed inputs, and leaves the correct, available inputs unchanged. Current live jobs can and do collect forecasts after the nominal model origin. Preserve their actual issue semantics. When a historical cutoff is requested explicitly, enforce both issue and availability. Repeat existing adapter, hindcast and release tests and the larger integration suite.

## Measured

Count of matching issue identifiers, evidence of actual receipt, refusal cases and unchanged valid forecast values.

## Results

Every internal label matched its archive issue across seven groups. The same 8,988 point and issue combinations and 3,212,010 numerical predictions parsed identically before and after the change. The archive inventory also remained identical.

Synthetic input with a future internal issue under an earlier filename entered the old historical path. The new reader rejects inconsistent issues. A file arriving five minutes late cannot enter a replay at the original issue hour.

New files carry a receipt bound to the provider group, issue and exact forecast bytes. Tests exercised later revisions, missing proof, an interrupted write, damaged files, retention and an ordinary live collection after the nominal start. All 37 focused checks passed.

The combined Python suite passed 2,725 tests. One optional build feature was skipped and one test was deselected. Existing legacy hindcasts can rely on labels and revised observations. Their evidence remains weaker than a forecast saved at issuance.

## Physics

An inflow arriving after a forecast was made cannot supply information to that forecast. This test concerns the timing of inputs and does not alter hydraulic equations.

## Prediction

The checks excluded delayed or incorrect input on the controlled cases and preserved existing valid forecast values. No new claim about river flow accuracy follows.

## Decision

Include the receipt and issue checks in the staged release. Use recorded forecasts for scoring. Do not certify old reconstructions as forecasts known at the time solely from their provider labels.

## Limitations

Issue labels describe a provider clock. They do not prove when an individual station forecast was retrieved, and legacy files lack independent evidence of first availability.

## Reproduction

See README.md for the frozen input inventory, comparison against the earlier adapter, and the six new regression tests plus their surrounding checks.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Include the receipt and issue checks in the staged release. Use recorded forecasts for scoring. Do not certify old reconstructions as forecasts known at the time solely from their provider labels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-issue-identity-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-issue-identity-20261231.json)
