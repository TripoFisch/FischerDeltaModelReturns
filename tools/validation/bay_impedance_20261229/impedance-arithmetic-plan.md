# Do two budget flags come from the velocity or the summation precision?

Why do the native whole-batch totals miss two strict tolerances while the independent recomputation passed the same 506 stored fields?

## Design

Read the exact archived float32 output from the original 506 mixed-tide cases. The whole-batch primary result shows two stricter-than-release budget misses in both candidates. Keep them as failed controls. Recompute each discharge in three ways without any new optimization. First use the current edge reader. Second promote both original float32 velocity endpoints to float64 before the addition. Third independently sum scalar endpoint products in native Python double precision with math.fsum. Do this on the complete exercise across all mesh resolutions including the original development forcing.

Separate representation and integration. On the exact failing contact rows evaluate a fresh native direct correction and the trial iterative correction. Record the current and widened sums, true source target, signed miss, row, contact, edge count, section area, whether the solver actually used the fallback, and velocities after publication. Keep whole-step and activation clocks fixed. Test whether widening changes the prescribed target, nominal velocity, or only the audit arithmetic.

Finally challenge the arithmetic repair on a mixed-scale positive and negative synthetic section with known endpoint values that are exactly representable as float32. Both sides must widen before their sum. Compare a second independent alternative, evaluating half contributions separately before summation, to the same scalar reference.

## Evidence and decision

All published velocity values must be unchanged and all archived masks preserved. Require the two wide formulas to agree with the scalar reference within 0.00000001 m³/s and all previously registered discharge thresholds to pass without changing tolerance. Keep the primary whole-batch failure separate. Do not revise the installed reader.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

Extending arithmetic precision cannot create a measurement more precise than field hardware. This test concerns the internal model audit only.
