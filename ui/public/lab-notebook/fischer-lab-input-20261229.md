# Does the improved pulse depend on the injection assumptions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-input-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The distribution improvement survived grid changes and single-series omissions but depended on release weighting.

## Question

The velocity-constrained variant improved the average when source mass followed flow. Can the finding survive changes in source support and grid size?

## Method

After scoring the initial set, retain the circulating-flow-weighted concentration case and its uniform open-water counterpart. Compare all curves at 12, 24 and 48 strips per half-section, at two smoothing scales, and on a declared mixture of injection weights. Check before and after removing each flume family in turn and retain the adverse cases.

## Measured

Require lower average distribution, peak and late fraction errors than both native parcel alternatives under each injection and resolution. Require retention under leaving one series out. Do not promote a mixture chosen from the evaluation cases.

## Results

With section mean and velocity variance constrained, flow-proportional input gave 2.96, 2.92 and 2.91 seconds of distribution error at 12, 24 and 48 strips per half. At the middle resolution uniform line loading gave 4.25.

The flow-proportional comparison retained lower average timing, distribution and tail errors after each separate omission. The uniform input failed, and switching to half the smoothing did not explain the discrepancy.

## Physics

Mass distributed by flow need not match a tipped trough. Numerical stability does not identify the physical source distribution.

## Prediction

The prior sensitivity gate required gains under both inputs. It failed.

## Decision

Reject retrospective choice of an injection weight. Keep both cases for the next independent test.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-input-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-input-20261229.json)
