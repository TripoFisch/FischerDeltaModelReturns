# Does passing a wave along a chain create or lose water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-wave-accounting-20261227.html) · River budgets and transport · 2026-12-27 · completed

The chain passed a 7,200 m³ pulse and a −1,800 m³ tributary change once each. All three downstream gauges received the expected net 5,400 m³.

## Question

Are the upstream changes counted once and conserved under fractional delays, including a branch joining part way along a reach?

## Method

Check a synthetic complete pulse and signed tributary on the gauge chain against an independently integrated piecewise linear hydrograph. Align to the exact onset and delayed knots. Compare both sampled and exact volumes, zero and constant cases, junction continuity, a nonzero terminal storage change, an interior data gap and a future-reading sentinel. Test with other distances and time steps.

## Measured

Require complete isolated anomalies to close within relative tolerance 1e-9, contributions to meet without jumps in discharge, no leakage beyond issue time and no duplicate contribution. Record terminal throughflow and distinguish a truncated pulse from net creation. These are perturbation checks only. They cannot close the unmeasured real river budget.

## Results

The chain passed a 7,200 m³ pulse and a −1,800 m³ tributary change once each. All three downstream gauges received the expected net 5,400 m³.

Complete test pulses at 300, 900 and 1,800 seconds gave 1,800, 5,400 and 10,800 m³. An initially misclassified partial pulse integrated to 2,151.5625 m³ at its knots versus 2,118.75 at uniform steps. The gap and future sentinel checks passed.

## Physics

Complete isolated pulses met the one part per billion tolerance. The partial case ended with 0.125 m³/s still flowing.

## Prediction

Synthetic inputs cannot measure forecast skill.

## Decision

Retain the accounting controls and the truncated case.

## Limitations

The real river also exchanges water with unobserved tributaries, diversions and storage.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the accounting controls and the truncated case.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-wave-accounting-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-wave-accounting-20261227.json)
