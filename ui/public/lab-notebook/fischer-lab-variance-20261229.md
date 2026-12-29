# Does the printed variance scale agree with the plotted smooth-bank measurements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-variance-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The published smooth-channel coefficient agrees with the plotted measurements despite an apparent variance scale discrepancy.

## Question

Why does a direct change-of-moment calculation give a tenfold difference for the smooth trapezoid?

## Method

After noticing the discrepancy, digitize the observed circles in Figure 21b independently of its dashed prediction. Compare their temporal variance with Table 11 as printed and under an explicit factor-ten sensitivity. Recalculate dispersion and test digitization tolerance and threshold sensitivity.

## Measured

Require a consistent units explanation across all three groups and two later distances. Keep the original measurements unchanged regardless. Report calculations and the printed routing result as different evidence. A reconstruction is not an erratum.

## Results

Using Table 11 literally yields 2,843 cm²/s against 282 printed in the same table. Reading only measured circles from Figure 21b gives 261 across all distances and 278 for the final pair.

Dividing the tabulated variances by ten as a test gives 284. The three printed-to-plotted variance ratios were 10.57, 11.02 and 10.83.

## Physics

Both the timing and plotted pulse widths support the smaller scale. The older record lacks raw traces needed to establish exactly what happened.

## Prediction

The discrepancy was discovered during reconstruction. The follow-up is a retrospective quality check.

## Decision

Keep the printed coefficient as the primary observation. Preserve the direct and rescaled alternatives without declaring an erratum.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-variance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-variance-20261229.json)
