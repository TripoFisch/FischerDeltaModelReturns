# What does measured lateral shear add?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-profile-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The shape of the velocity distribution mattered, even at similar width and speed.

## Question

Does the laboratory velocity distribution explain errors when the width and depth alone cannot?

## Method

Use measured profiles or physical information about cross-section velocity variation only where actually reported. Compare depth-only diffusion, the Sturgeon default profile, a geometry-based correction and integration of resolved shear where available. Keep assumptions separate from fitted numbers.

## Measured

Compare all supported trials with their original units, sign, dimensionless normalization and documented measurement uncertainty. A coefficient needs lower pooled and family errors on supported cases than the current Sturgeon comparator, without separate gains fitted to each run. Require conservation, convergence and a separate successful field check before recommending any model change. No competitor forecast claim from laboratory data.

## Results

The seven sloped cases had an error factor of 1.89 using native parabolic shear, 1.59 using measured variance times mixing time, and 1.17 using integration of measured velocity contours.

The original author's full integration gave 1.14. Forcing the scan reconstruction to reproduce total measured variance improved neither the typical steady estimate nor the smooth-bank result.

## Physics

Spatial arrangement and slow-water connectivity matter in addition to variance.

## Prediction

The velocity-constrained steady result gave a factor of 1.32. The later pulse result needs separate interpretation.

## Decision

Test measured profiles selectively before replacing bulk coefficients.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-profile-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-profile-20261229.json)
