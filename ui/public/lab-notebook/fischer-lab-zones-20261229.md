# Can a slow-bank zone and a fast core stand in for a detailed survey?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-zones-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

A single velocity variance cannot tell us how much slow water communicates with the core.

## Question

How informative is the measured cross-section velocity variance without the original flow field?

## Method

Compare a positive power-law velocity profile and a two-zone bank approximation constrained by measured mean and variance. Test a correction for vertical velocity variability and the effect of assigning part of the exchange to the bed. Apply the same formulas to all supported trapezoids. Compare to the published full-profile Taylor calculation separately.

## Measured

Compare all supported trials with their original units, sign, dimensionless normalization and documented measurement uncertainty. A coefficient needs lower pooled and family errors on supported cases than the current Sturgeon comparator, without separate gains fitted to each run. Require conservation, convergence and a separate successful field check before recommending any model change. No competitor forecast claim from laboratory data.

## Results

For seven sloping sections the ideal power profile and stagnant-bank alternative gave typical factors of 1.49 and 1.50, versus 1.89 for the native parabola. The surveyed integration reached 1.17.

After subtracting a vertical variance estimate and adding bed dispersion, factors became 1.37 and 2.09. The two-zone ratio of 31.42 at the paired sections more than doubled the observed contrast.

## Physics

Each ideal profile has the same mean and variance by construction but a different steady shear integral.

## Prediction

The alternatives were weaker at the field section. None identifies actual bank exchange from variance alone.

## Decision

Reject a general substitution based only on a measured velocity variance.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-zones-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-zones-20261229.json)
