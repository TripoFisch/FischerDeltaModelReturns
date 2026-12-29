# Does the measured pattern of exchange explain the local pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-mixing-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The conservative strip solver showed a conditional timing gain, with a decisive dependence on what is sampled.

## Question

Can a finite-volume transverse exchange calculation using the digitized velocity distribution reproduce a transient group concentration pulse?

## Method

Solve a conservative advection and transverse mixing problem in measured strips. Test different physically motivated injection and observation weights. Check elapsed time, moments, tails, mass and mesh convergence separately. Compare against the native parcels and bulk coefficient alternatives on the same curves.

## Measured

Require further field checks plus smaller timing, spread and tail errors than the existing alternatives under stable discretization. A concentration result cannot be credited to a first-passage or flux calculation without checking the observation operator.

## Results

The principal uniform open-water calculation gave a distribution error of 4.01 seconds and peak error of 3.88 against 4.07 and 3.82 with Deng parcels. That does not meet both checks.

With measured variance, flow-weighted dosing and a concentration observation, the errors fell to 2.92 and 2.05. Replacing concentration by the flow crossing the section would yield 2.16 and 1.49, a different target.

## Physics

Distinguishing an instrument reading from transported mass prevents a misleading improvement.

## Prediction

The additional physical assumptions are not verified for every release. The principal candidate fails the timing gate.

## Decision

Preserve the strip method for controlled trials. Do not promote a flux curve as a concentration forecast.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-mixing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-mixing-20261229.json)
