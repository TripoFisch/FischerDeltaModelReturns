# Which of the dimensionless coefficients can be reproduced?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-dimensions-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The native arithmetic agrees with its definitions. Some printed scale factors differ from reconstruction.

## Question

Can a direct conversion of the reported laboratory quantities reproduce the published dispersion normalization and native mathematical functions?

## Method

Verify dimensions, cross-section width and hydraulic radius conventions. Compare direct arithmetic, any available raw moments and the published nondimensional numbers before interpreting physics. Check roundoff and scanned ambiguities.

## Measured

Require a single traceable unit convention, no tuning to force agreement, and clearly separated independent measurements and derived terms.

## Results

Across 21 series the reconstructed K divided by radius times overall shear speed stayed within 5% of the published dimensionless coefficient. The vertical value for 2600 was 0.548 against 0.52.

All six rough-slope estimates from velocity variance and mixing time agreed with the historical approximation within 0.3%. For the first 3000 group, measured time divided by the reported scale gave 3.08 against 3.8 in Table 32.

## Physics

Rough-bottom tables use bed shear, while the hydraulic radius normalization uses overall shear.

## Prediction

Small normalization differences do not explain the large profile errors.

## Decision

Retain published values alongside direct computations. Do not tune dimensions to reproduce rounding.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-dimensions-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-dimensions-20261229.json)
