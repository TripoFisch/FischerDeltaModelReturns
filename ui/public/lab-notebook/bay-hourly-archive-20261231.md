# Can we keep every forecast hour without changing the existing scores?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-hourly-archive-20261231.html) · Forecast verification · 2026-12-31 · completed

One private Bay run kept 36,480 more hourly predictions through day 14. All 14,744 shared values agreed exactly with the original ledger. The extra information needs about 331 KiB per issue.

## Question

Can we recover those predictions directly from one fresh issue and preserve a trustworthy record at modest cost?

## Method

Rehearse a private Bay issue. Re-extract its station series at hourly targets and check every shared value against the ordinary publication ledger. Retain only extra hours.

Reject duplicate targets, cross-version values, corrupted data or unverified publication time. Do not combine the resulting series with earlier scores.

## Measured

Matched targets, additional predictions, missing hours, bytes per issue and additional CPU time.

## Results

The full issue contained 15,010 ordinary predictions. Through hour 336 it contained 9,021 targets at 93 point mappings in the primary variant and 5,723 at 59 in the Sturgeon variant. Mapping counts overlap and are not counts of distinct gauges.

The extra hours supplied 22,320 and 14,160 values respectively, with 4,320 paired source values. No common targets differed. All nine constructed checks passed.

Compression reduced 1,116,353 bytes to 338,878. Two such issues daily would add about 662 KiB per day. Extraction, compression and recovery took 4.76 CPU seconds on the compute server.

## Physics

The fields themselves are unchanged.

## Prediction

No new forecast skill is being estimated.

## Decision

Accept separate hourly capture for testing on new issues. Keep past scores on their original schedule until long-lead measurements are available.

## Limitations

A new snapshot cannot establish past predictions that were never saved. More frequent targets cannot establish better forecast accuracy.

This was one private rehearsal of the 01:15 UTC issue, not a new public forecast. Interpolation at hourly targets need not imply hourly resolution in its forcing.

## Reproduction

Use the ordinary station ledger after both variants of a private Bay publication. Call extra_hours.build with the prepared publication directory, ledger connection, numerical issue and matching token. Check its report and then run the companion tests.

The digest identifies this private extraction. A fresh publication creates a new token. Compare recovered numeric values rather than expecting a new token to produce the same digest.

## Record history

- 2026-12-31 · Registered the numerical identity, provenance and cost checks before the extraction.
- 2026-12-31 · Both size and CPU checks passed. No public scores were changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-hourly-archive-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-hourly-archive-20261231.json)
