# Do two budget flags come from the velocity or the summation precision?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-arithmetic-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The two strict budget failures disappear when both stored velocities are widened before their sum.

## Question

Why do the native whole-batch totals miss two strict tolerances while the independent recomputation passed the same 506 stored fields?

## Method

Read the exact archived float32 output from the original 506 mixed-tide cases. The whole-batch primary result shows two stricter-than-release budget misses in both candidates. Keep them as failed controls. Recompute each discharge in three ways without any new optimization. First use the current edge reader. Second promote both original float32 velocity endpoints to float64 before the addition. Third independently sum scalar endpoint products in native Python double precision with math.fsum. Do this on the complete exercise across all mesh resolutions including the original development forcing.

Separate representation and integration. On the exact failing contact rows evaluate a fresh native direct correction and the trial iterative correction. Record the current and widened sums, true source target, signed miss, row, contact, edge count, section area, whether the solver actually used the fallback, and velocities after publication. Keep whole-step and activation clocks fixed. Test whether widening changes the prescribed target, nominal velocity, or only the audit arithmetic.

Finally challenge the arithmetic repair on a mixed-scale positive and negative synthetic section with known endpoint values that are exactly representable as float32. Both sides must widen before their sum. Compare a second independent alternative, evaluating half contributions separately before summation, to the same scalar reference.

## Measured

All published velocity values must be unchanged and all archived masks preserved. Require the two wide formulas to agree with the scalar reference within 0.00000001 m³/s and all previously registered discharge thresholds to pass without changing tolerance. Keep the primary whole-batch failure separate. Do not revise the installed reader.

## Results

Both methods failed at older contact 13, rows 98 and 404. Signed differences of −0.000118 and −0.000120 m³/s shrank to about −0.000024 and −0.000022 m³/s using the same stored fields.

Double endpoint addition, separate endpoint products and an independent compensated scalar sum all passed 23,622 strict section checks. Even the original arithmetic passed every release tolerance.

Four compact endpoint witnesses preserve the 42 individual edges at all 762 grid-times and reproduce the original flagged locations.

## Physics

The single-precision addition happens before the multiplication by the physical area. The velocity field was unchanged in these recalculations.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Retain wider section integration for a separate software review. The original failed whole-call result stands.

## Limitations

Extending arithmetic precision cannot create a measurement more precise than field hardware. This test concerns the internal model audit only.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain wider section integration for a separate software review. The original failed whole-call result stands.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-arithmetic-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-arithmetic-20261229.json)
