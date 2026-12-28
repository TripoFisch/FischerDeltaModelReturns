# Quadratic coastal streamfunction: better tangent jumps, rejected gradients

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-linear-transport-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

E4 conserves the added water budget and both seam moments at all 16 fixed development times, but four times fail the unchanged gradient requirement. Full-cohort, native and particle expansion stopped; production remains unchanged.

## Question

Does allowing transport to vary within each triangle repair E3’s constrained constant-vector failure while preserving conservation and a stable particle-compatible current field?

## Method

Freeze the P2 method at 08:14:40UTC before its field outcomes and before receipt of the later E3 current scores. Use the same 16 already exposed development points and exact serialized geometry, with no observed-current or dye fitting.

Use continuous quadratic streamfunctions on1,217 vertices and3,459 edge midpoints. Their rotated gradients are linear, divergence-free transport increments carried directly as q/H; no nodal velocity projection.

Match zeroth and centered first normal-transport moments on all 66 join edges; preserve zero added shore flux, continuous interior normal transport and every-cell added conservation. Retain the unmatched quadratic trace component.

Minimize the declared fixed integral of squared streamfunction gradient divided by spatial bed depth, with 16×16 Duffy quadrature and an8×8 diagnostic comparison. Use unchanged quadratic temporal bubbles and hi/lo float32 coefficient serialization.

Keep the original speed, gradient and tangential-jump thresholds. Evaluate continuous speed/gradient extrema through edge stationary polynomials, retaining the original seven-point speed panel; stop expansion if any development gate fails.

## Measured

All 16 times in double precision and serialized hi/lo reconstruction: cell, shore, internal normal, global boundary and both seam-moment residuals.

Continuous maximum speed and within-cell gradient, maximum tangential jump, five fixed seam trace points and common Bay-strong support.

Matched E3/E4 development comparisons, energy quadrature change, source identity and actual compute resource readback.

## Results

12 of16 development times pass every gate; hour0 and fractions0.25,0.5,0.75 fail the gradient gate. Both precision modes retain the failures. No full-cohort/native or particle E4 run followed.

Gradient/control ratios at the four failures are2.33078,2.10657,2.08769 and2.09619 against the unchanged limit2. E4 has a larger maximum gradient than E3 at all 16 matched development times.

Tangential jump improves at 15 times and worsens at one. Its maximum ratio is0.64738 against the limit1; the maximum analytic speed ratio is1.00059349 against the limit2.

All budget and first-moment gates pass. Maximum interior normal residual is5.48e-11m3/s, zeroth seam residual2.55e-11m3/s and first-moment residual2.37e-11m3/s. These are numerical closure checks, not observed environmental accuracy.

The8×8-to 16×16 energy-assembly relative norm change is6.32e-9. Seven manufactured/operator tests pass. The compute run uses3.208972 CPU seconds and502,784,000 bytes peak memory under 1 CPU/2 GiB/zero-swap/300-second limits.

An independent review of all four failed triangles uses separate2x2 gradient solves and125,751 dense points per triangle. It reproduces every failure to 1.1e-18 absolute gradient difference; each maximum is already at a vertex, so rejection is not a stationary-root artifact.

## Physics

The richer transport space retains exact added conservation and improves most matched tangent-jump diagnostics, but fails local gradient requirements even on the original development points. Added conservation preserves the baseline absolute water-budget residual; it does not repair the full hydraulics.

## Prediction

No observed-current improvement, actual spill accuracy or forecast skill is established. The rejected E4 candidate was not advanced to native or dye testing.

## Decision

Do not promote or tune E4. Preserve the complete negative result and reusable conservative mathematics. Investigate the separate particle-timestep sensitivity affecting both baseline and E3 before drawing transport-performance conclusions.

## Limitations

The16 points are reused development support, not independent events or a forecast test. All 1345 cohort checks would be required if a later candidate passed development.

E4 simultaneously changes polynomial space, first-moment constraints and energy integration; this is not an isolated estimate of polynomial-order benefit.

Linear normal transport matches only the first two moments of the desired quadratic profile. Tangential continuity and smoothness do not follow from a continuous streamfunction.

Analytic stationary polynomials are solved in floating point, not with certified interval arithmetic; manufactured dense-sampling comparisons and finite-root guards are retained.

No E4 native serialization or particle carrier has been deployed. Numerical conservation alone is insufficient for promotion.

## Reproduction

Extract the frozen source archive and run python -m tools.validation.coastal_flux_e4.probe FROZEN_COASTAL_INPUT_ROOT NEW_OUTPUT. The declaration binds all source, series and serialized geometry hashes.

Run python -m pytest tools/validation/coastal_flux_e4/test_method.py -q for seven manufactured conservation, polynomial, moment, quadrature, time and extrema checks.

Source archive SHA256 b7d1167d67db3179154d7e4393b445293f0da2b2b47467e5b444681d6ba73e00; frozen plan SHA256 b5c8a6764115aaa43789dd2095708b646ce4db8f941aa53f850276c4d5d58936. Actual launch and resource readback are separate evidence files.

## Record history

- 2026-12-05 · Method frozen before E4 outcomes, then the completed16-point probe was recorded with four failed gradient checks and all successful conservation checks. Full/native expansion stopped without tuning thresholds or parameters.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-linear-transport-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-linear-transport-20261205.json)
