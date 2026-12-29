# Is September’s historical water mismatch exactly the revised substep rule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-substeps-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A single divided interval accounts for the historical hash change. The effect on the original free trace is small.

## Question

The direct September 18 reconstruction stops at a channel flow hash mismatch. Version 2.1.3 integrates intermediate discharges on divided steps.

## Method

Reconstruct both clocks from the same hydraulic solve. Require the endpoint-only result to reproduce the public September 18 water, starting-state and free trajectory checksums. Compare every unchanged interval and every changed field. Establish revised warm state independently, verify salt, water budgets and compare both protocols. Keep revised water as the primary paired comparison only after identifying the entire discrepancy. Abort on any unaccounted difference.

## Measured

Require exact SHA-256 identities for historical controls and unchanged hydraulic quantities. No relaxation of the 43-station, two-marsh or inventory thresholds. Report the size and time of every affected interval.

## Results

Hydraulic step 677 consists of two 150-second parts. There are 1,070 differing channel-flow array entries and nineteen opening-flow entries. Stored channel volume, pool volume and external flows are unchanged.

Taking the earlier endpoint convention restores the archived checksums and every original free prediction. Integrating the actual parts produces a maximum absolute difference of 0.02893 µS/cm across the 1,344 samples at eight locations.

The corrected control is common to every September candidate. Neither fitting targets nor a changed error threshold was required to explain the mismatch.

## Physics

A constant final rate need not transfer the same volume as integrating unequal intermediate rates. A different digest requires an explanation even when the effect looks negligible.

## Prediction

The size of this discrepancy is specific to this issue. It does not validate a general assumption about divided steps.

## Decision

Use integrated substep discharges and retain the endpoint-only comparison as a regression check.

## Limitations

The test uses one additional historical launch. Scores are station RMS errors in µS/cm. Future external conditions are reconstructed. There is no prospective forecast, unobserved year or direct DSM2 QUAL match on this date.

The previous September 18 salinity results were public before this test. The failed water hash has been seen. No candidate score has been read.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-substeps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-substeps-20261229.json)
