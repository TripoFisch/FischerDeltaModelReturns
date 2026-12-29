# Can finite-distance parcel arrival statistics reproduce the measured spreading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-arrival-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The native shear model overpredicted spreading in several smooth-sided flumes.

## Question

How much of the coefficient comparison depends on distance from release and unresolved mixing?

## Method

Use native Sturgeon parcel arrival routines across one or more measured pairs of observation sections under reported geometry. Compare theoretical asymptotes, change-of-moment estimates and actual laboratory values only where distance and release support match. Vary the representation of shear and storage with explicit assumptions.

## Measured

Compare all supported trials with their original units, sign, dimensionless normalization and documented measurement uncertainty. A coefficient needs lower pooled and family errors on supported cases than the current Sturgeon comparator, without separate gains fitted to each run. Require conservation, convergence and a separate successful field check before recommending any model change. No competitor forecast claim from laboratory data.

## Results

Across 13 rough-bank groups the native Deng and Elder calculations gave mean absolute arrival centroid errors of 2.11 and 2.03 seconds, respectively. Their temporal spread errors were 3.57 and 3.27 seconds.

On series 2600 the Deng moment estimate was 4,075 cm²/s against a preferred 120. Added pocket storage increased rough-bank mean timing error to 8.06 seconds and yielded censored events.

## Physics

Short reaches can retain an unmixed cross-channel structure. One storage ratio cannot replace the observed shape.

## Prediction

Centroids partly reuse measured travel speeds. These are conditional passage tests.

## Decision

Reject uniform extra storage for these flumes. Keep velocity and observation support separate.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-arrival-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-arrival-20261229.json)
