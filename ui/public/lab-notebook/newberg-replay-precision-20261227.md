# Can two systems reproduce the Newberg error calculations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/newberg-replay-precision-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

Linux reproduced ten one-step floating-point discrepancies. Explicit multiplication for squared errors reproduced every saved field exactly on both Linux and Windows.

## Question

Why did the same archived forecast test pass locally and fail in GitHub Actions?

## Method

Use the original receipt on both systems and verify all numbers and decisions against the frozen controls.

## Measured

Maximum difference in the reported error statistics and exact agreement of all controls and decisions.

## Results

Linux reproduced ten one-step floating-point discrepancies. Explicit multiplication for squared errors reproduced every saved field exactly on both Linux and Windows.

The previous operation matched on Windows. More precise summation alone left the differences unchanged on Linux.

## Physics

No hydrology or forecast inputs changed.

## Prediction

The identical 951 verification pairs give the same decisions in both age checks.

## Decision

Keep the arithmetic repair and strict comparison. Preserve the original scorer and all saved receipts.

## Limitations

Reproduction was checked with Python 3.13.5 on Linux and Python 3.14.7 on Windows.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Raw histories stay with their custodians.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new reproducibility checks.
- 2026-12-27 · Results checked on 27 December UTC. Keep the arithmetic repair and strict comparison. Preserve the original scorer and all saved receipts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/newberg-replay-precision-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/newberg-replay-precision-20261227.json)
