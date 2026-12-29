# How stable is a historical solution under actual measurement timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-clock-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

A five-percent speed perturbation changed which method best timed the peak.

## Question

Does the approximately five percent verification tolerance on mean velocity move the peak by as much as the proposed improvement?

## Method

Perturb all supported flows by plus or minus five percent in the native and velocity-constrained concentration cases, keeping the same time grid, concentrations and transfer properties. Compare elapsed-time sensitivity and repeated-curve coverage. Report uncalibrated cases separately.

## Measured

Require a consistent direction of change across the velocity perturbations. A five percent perturbation is an input scenario, not a probability bound or a substitute for the missing calibration.

## Results

At nominal speed the measured-variance, flow-weighted concentration model missed by 2.05 seconds against 3.82 for Deng parcels. At 5% greater speed the comparison became 1.97 against 1.34.

At 5% lower speed the late fraction error rose to 5.3 points against 3.7 for Deng. Within the four series with in-range meter support, nominal late error also rose from 2.7 to 3.9 points.

## Physics

Small travel-time shifts can mask or mimic an apparent change in dispersion.

## Prediction

The five-percent scenarios are sensitivity checks. Two additional sections lacked meter calibration at their low flows.

## Decision

Do not promote the nominal timing gain without independent speed and release measurements.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-clock-20261229.json)
