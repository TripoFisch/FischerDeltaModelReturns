# Can the tracer calculation be trusted independently of the coefficient?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-resolution-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

The main native runs kept all events, but small samples and short cutoffs can bias dispersion.

## Question

Are finite parcels, a short observation window or time-step errors obscuring the physics?

## Method

Test repeat seeds, sample counts, time refinement, late parcel loss, material conservation and a known analytic reference. Keep deterministic numerical smearing separate from physical dispersion. Retain any cases that cannot attain an asymptote.

## Measured

Require conservation within declared tolerance, convergence under refinement and explicit counts for invalid or censored estimates before mechanistic claims. Artificially censored tests cannot be promoted.

## Results

Each of the two standard calculations produced all 491,520 events within the window. The bank-storage sensitivity left 1,470 unobserved and one beyond cutoff.

At 3000 the between-seed spread in estimated K fell from 1,141 cm²/s with 64 parcels to 127 with 16,384. Time refinement alone did not remove seed noise.

## Physics

Finite parcel counts and an incomplete tail affect second moments.

## Prediction

The large differences between smooth and rough cases were not removed by numerical refinement.

## Decision

Carry censor counts and seed sweeps into future pulse tests.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-resolution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-resolution-20261229.json)
