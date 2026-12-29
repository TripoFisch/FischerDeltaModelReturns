# Does a nonlinear bed stress law carry a tidal reversal across seasons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-drag-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

A quadratic bed stress with a fitted residual and constant mixing met the velocity and reversal tests in seven of twelve periods. It did not clear both fresh May records.

## Question

Can the measured layer response be reproduced without importing the residual current from a different station?

## Method

Use the same first and second UTC fortnights as the outlook. Drive two equal-volume layers with the observed mean only. Compare identical velocities, the original Roe residual fit, a locally estimated velocity and acceleration with residual, and a tidal-phase alternative fitted to the observed shear. Test the unseen May records with every law already frozen.

Integrate bottom drag proportional to the signed square of the lower velocity, with a depth scale from the measured bin column and a positive damping rate for upper-lower velocity differences. Compare zero additional exchange forcing with one constant inferred for the first fortnight only. Fit the positive bed and mixing coefficients in the first fortnight by a bounded search in the measured integrated tendency. A second high-risk option lets mixing scale with the magnitude of the moving mean. The constant term absorbs all unrepresented gradients and flow structure, so it cannot establish a measured pressure.

Use implicit time stepping, reset shear to zero after gaps and at the start of the test, and remove a common one-hour warm-up after every reset. Check identical time support, mean closure, discrete balance and sign of the drag work. Record adverse timing outcomes separately by direction. Do not assume harmonic coincidence means every reversal happens earlier at depth.

## Measured

Require at least 80% valid support in both fortnights. Require lower RMS error and lower jointly matched reversal error in both directions than the equal-velocity control, at least twelve paired events in each direction, and no reduction in matched events on both fresh May tests. Maintain layer-average errors below 10⁻¹² m/s and never report a hydraulic, pressure or forecast gain from a measured mean input.

## Results

Given the measured mean, CM24 May layer RMSE fell from 0.0899 to 0.0607 m/s. Timing improved from 13.25 to 8.62 minutes for flood and from 3.48 to 2.99 for ebb. Both retained all eligible pairs.

For CM31 May the same model lowered RMSE from 0.0843 to 0.0423 m/s and flood error from 14.92 to 6.42 minutes. Ebb error increased from 6.09 to 6.19 minutes. The difference was smaller than one instrument interval, but did not meet the no-regression rule.

Zero extra forcing passed all criteria on one of twelve supported records. Speed-dependent mixing passed two. The local regression and harmonic shear each passed five. All stress integrations closed the discrete balance and the drag terms performed no positive work.

## Physics

The fitted forcing cannot isolate density-driven pressure. Bed drag alone did not explain the observations across the network. The thickness used was the sampled column.

## Prediction

This experiment required the observed current throughout the test period. The gains apply to reconstructing flow at depth only.

## Decision

Keep the constant-forcing variant as a reference for testing independent pressure measurements. Do not adopt the fitted coefficients in the operating solver.

## Limitations

An initial vertical velocity profile and the measured future depth mean come from the same acoustic instrument. The estimated forcing and damping need independent physical corroboration before use in a model.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the constant-forcing variant as a reference for testing independent pressure measurements. Do not adopt the fitted coefficients in the operating solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-drag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-drag-20261229.json)
