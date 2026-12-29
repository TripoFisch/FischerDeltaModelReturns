# Can a few measured velocity sections reproduce the full integration?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-isovels-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

Tracing the measured speed contours recovered the rough-bank pattern better than the smooth one.

## Question

How sensitive are the slope results to the spatial pattern of shear and mixing at the margins?

## Method

Estimate lateral velocity bands from measured contour diagrams in Figures 21a and 39a–44a. Approximate their local depth, vertical mean velocity, the rough porous margin and its uncertain width. Compute the steady dispersion integral in symmetric strips, vary the mesh and pore convention, and compare with the published integral and tracer estimates separately.

## Measured

Require low reproduction discrepancy and a directional gain across both smooth and rough banks before suggesting a repeat study at field scale. A traced diagram has substantial spatial uncertainty.

## Results

The reconstructed 3000 result was 3,767 cm²/s against the historical integration of 3,711. The smooth 3300 reconstruction gave 369 against the author's 203.

At 3000 changing pore fraction from 10% to 30% shifted the estimate from 3,224 to 4,350. Raising the number of strips per half from 64 to 256 shifted the main estimate by only 3 cm²/s.

## Physics

Where rock constrains exchange, effective water area has a measurable influence. Scanned contours resolve near-wall shear imperfectly.

## Prediction

Historical calculations were not reproduced exactly and are not independent validation observations.

## Decision

Use the sensitivity range and obtain measured velocities before transferring the rule.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-isovels-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-isovels-20261229.json)
