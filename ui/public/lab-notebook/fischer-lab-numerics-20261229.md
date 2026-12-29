# How much dispersion does the discretization create?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-numerics-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

Conserving the transverse exchange isolated physical spreading from longitudinal grid blur.

## Question

Does a numerical update blur the pulse independently of its physical dispersion?

## Method

Verify analytical first passage for a uniform advective benchmark, finite-measurement-time integration and parcel count sensitivity. Test a deliberately diffusive external upwind reference separately from native methods. Compare quadrature and cross-section refinements against analytical limits.

## Measured

Require conservation, stable refinement and an explicit estimate of unresolved numerical error before crediting model differences. The external reference cannot be attributed to the operational solver.

## Results

The synthetic upwind control reproduced added dispersion of U times grid spacing times one minus the Courant number, divided by two. Uniform advection gave the expected travel time with effectively zero physical spread.

At 640 cells each analytic shear integral agreed within 0.004%. Across the main measured profiles, doubling the Fourier period changed pulse distribution error by less than 0.00000001 seconds.

## Physics

A scaled time-moment calculation resolved an initial numerical precision failure on the long synthetic reach.

## Prediction

These are numerical controls. The deliberately diffusive upwind calculation was separate from Sturgeon's native parcels.

## Decision

Retain the physical and numerical controls as independent diagnostics.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-numerics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-numerics-20261229.json)
