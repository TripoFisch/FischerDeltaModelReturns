# Midpoint time accuracy: bounded error control on fixed manufactured physics

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-midpoint-accuracy-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

All 22 adaptive controls stay below the frozen 2.5% error target, with a worst error of 1.60466% against the exact semidiscrete solution. Cost rises; spatial dispersion and native Layered Gate remain unchanged.

## Question

Can the unchanged energy-preserving midpoint step also control time error on the full original manufactured cohort, while rejected trials book no water or work?

## Method

Freeze fixed maximum steps 0.125/0.0625 seconds and a step-doubling controller with a 2% estimated energy-norm budget and 2.5% actual accuracy target before outcomes. Accept two actual half steps without extrapolation.

Map all 30 original source IDs to 21 exact graph inputs using geometry, initial state, forcing and output-clock hashes. Keep the normalized oscillator separate; retain all original timestamps and every failure.

Use independent normal-mode references for autonomous equations and an augmented sine/cosine matrix exponential for prescribed forcing. Do not use these references in controller decisions.

Run three batches sequentially under one 2 CPU/6 GiB/0 swap reservation, finite wall limits, a 2 GB raw-array bound and an 11:00 UTC cutoff. Retain all attempted steps and original-output fields.

## Measured

All 66 ordinary runs complete. The separate intentional cap control refuses after two trials/six solves with bitwise unchanged state and zero committed water/source/work. No unexpected failure, timeout or unexecuted case occurs.

The frozen scorer passes all 67 records and fixed-refinement checks. Eight pre-execution analytic/refusal/tamper tests and three public-integrity tests pass.

All 303 retained raw/scored/compact-prior files restore from one lossless archive in 74 public fragments below 8 MB. Original source, input mapping, resource receipts and prior independent review are public.

## Results

All 22 adaptive controls meet the 2.5% maximum common-time weighted state-error target. The worst is 1.60465956%, on the retained coupled 60 clock. This is exact semidiscrete manufactured accuracy, not continuum or observed Gate skill.

Finer fixed steps reduce error, but the worst errors remain 42.8816% at 0.125 seconds and 10.9206% at 0.0625 seconds. Their respective integration costs are 59.17 and 117.65 CPU seconds; adaptive costs 378.44 CPU seconds and 4,938,942 solves.

A post-run full-support comparison of unchanged Stage 1 midpoint states finds errors approaching 200% during retained-clock trajectories despite smaller endpoint errors. Adaptive maxima on the same support are 1.539–1.605%. Finite-column error falls from 34.1384% to 1.5978%; prescribed-work error from 4.4985% to 0.8921%.

Maximum water residual is 3.92e-8 m³, momentum residual 9.87e-16 m/s, and energy/work residual 4.59e-11 m⁵/s². All frozen tolerances pass. Nineteen ordinary rejected trials and the two intentional rejects book nothing.

The three numerical batches consume 568.88 CPU seconds and peak at 531.75 MB; scoring adds 16.78 CPU seconds. Raw and signed-error arrays total 844.88 MB before compression, below the 2 GB cap.

## Physics

A composition of actual midpoint half steps preserves the same fixed quadratic energy metric. Step doubling supplies a local error estimate; exact-reference tests separately verify the global target on this finite cohort.

## Prediction

No native Gate solver, regional forecast, physical mixing or observed-current prediction was changed or scored.

## Decision

Retain a standalone numerical accuracy-control component. Do not promote it to a nonlinear layered/native solver without separate geometry, stratification, wet/dry and coupling work.

## Limitations

The 2.5% target is a global physically weighted state norm, not a 2.5% pointwise velocity or level bound. Signed component errors and maxima remain available.

Fixed positive coefficients are essential to the energy proof. Nonlinear changing geometry, stratification, wet/dry limiting, momentum advection, friction/wind and real basin coupling remain unvalidated.

Spatial dispersion is unchanged. Unwrapped phase is claimed only on sufficiently resolved periodic control clocks; other families report wrapped phase and signed state/amplitude errors.

Full fields are retained at original timestamps. Fine-substep residual extrema are producer summaries; the independent audit does not claim unretained full-substep fields.

The first Windows reproduction stopped on a ratio of null-mode errors below the frozen 1e-10 floor. The packaging comparator now records those ratios separately while enforcing error values, floor membership and all decisions. Both reports and the failed helper remain retained; scientific code and thresholds are unchanged.

## Reproduction

Download every linked package file preserving paths from manifest.json, including all 74 gzip fragments. Save browser-served Python text downloads under their original .py names.

Run python tools/validation/gate_midpoint_accuracy/reproduce.py --output NEW_DIRECTORY. It checks all bytes, restores 303 files, reruns the independent audit, compares signed errors and reproduces the Stage 1 comparison. NumPy/SciPy are required; network/native bindings are not.

Run python -m unittest discover -s tools/validation/gate_midpoint_accuracy -p test*.py -v. Exact run commands, clock bounds and source hashes are retained.

## Record history

- 2026-12-06 · Source/reference/scorer and full-input mapping frozen at 10:08:37 UTC before outcomes. Root and Gate reviewers checked signs, rejection booking and reference scope. All numerical batches finished before 10:21 UTC. Later public-packaging changes do not modify the frozen scientific source.
- 2026-12-06 · Appended a read-only native integration review after the completed experiment. It identifies exact accepted-transfer, donor-cap, boundary-clock and restart requirements; no frozen experiment source, threshold or result changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-midpoint-accuracy-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-midpoint-accuracy-20261206.json)
