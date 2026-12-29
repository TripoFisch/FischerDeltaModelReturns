# Do the laboratory curves support a bulk pulse model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-wave-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

A steady spreading coefficient did not predict the arrival of a short salt pulse.

## Question

Can a model that matches a reported dispersion coefficient also reproduce the timing, width and tail of the finite pulse?

## Method

Read the published group-mean concentration histories of the six rough-bank series. Use the individual input release distances and timings. Normalize each group separately because injected mass differs by group. Compare empirical passage distributions with the native parcel method, a fixed-coefficient approximation and a laterally resolved calculation. Preserve source inconsistencies and missing smooth-side histories.

## Measured

Require smaller distribution and peak errors without material loss of late arrivals. The same observations supply velocity information, so shape comparisons are conditional. Never score a measured injection as a blind transport forecast.

## Results

Even substituting the actual measured coefficient into a one-dimensional concentration formula left 11.76 seconds of peak error across six rough-bank series. Native Deng parcels gave 3.82 seconds and Elder parcels 3.01.

Matching measured velocity variance with a flow-weighted dose gave 2.05 seconds of peak error and 2.92 seconds of distribution error. With a uniform line dose distribution error rose to 4.25 seconds.

## Physics

Before full lateral mixing, the shape and source distribution carry information that one coefficient cannot represent.

## Prediction

The observed curves support the mechanism but the release weighting remains uncertain.

## Decision

Keep the finite-time comparison and reject selecting a dose distribution from these outcomes.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-wave-20261229.json)
