# How does the default river dispersion formula perform in these flumes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-coefficient-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

A physical split improved typical error across the 21 flume series, with a large remaining miss at the constriction.

## Question

Does the shortcut distinguish bed roughness from shear created by deliberately rough sidewalls?

## Method

Apply the native Sturgeon Fischer coefficient to the measured inputs for all supported runs. Compare the implied long-time coefficient under the profile and lateral exchange settings, the vertical-shear prediction and the author's published run-specific analysis if available. Report ratios by flume family.

## Measured

Compare all supported trials with their original units, sign, dimensionless normalization and documented measurement uncertainty. A coefficient needs lower pooled and family errors on supported cases than the current Sturgeon comparator, without separate gains fitted to each run. Require conservation, convergence and a separate successful field check before recommending any model change. No competitor forecast claim from laboratory data.

## Results

The river shortcut gave a factor of 6.33 and the parabolic profile with Deng mixing 5.97. Switching unobstructed rectangles to vertical shear reduced that to 2.02. Adding reconstructed sloping-section velocities gave 1.72.

That final comparison improved 18 series, worsened two and tied one relative to parabolic shear. Both versions still overshot the constricted case by 14.1 times.

## Physics

Most plain laboratory rectangles lack the lateral speed variation assumed by a natural river shortcut.

## Prediction

These flumes cannot establish a portable field selection rule. The native parabolic method was closer at Renton.

## Decision

Keep the mechanism split as a research control only.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-coefficient-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-coefficient-20261229.json)
