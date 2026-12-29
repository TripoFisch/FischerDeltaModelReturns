# How much of a tracer signal is numerical spreading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/green-dye-stability-20261229.html) · Duwamish measured reversals · 2026-12-29 · completed

Spatial resolution mattered more than the difference between some physical coefficients.

## Question

Can we distinguish physical dispersion from the integration algorithm and digitization errors?

## Method

Test mass, direction and dispersion in synthetic flows, compare mesh sizes and perturb measurement timing, speed or placement. Mark any relative improvement within those ranges as unresolved.

## Measured

Require nonnegative mass, no unexplained loss above 1e-8 of injected mass and stable bulk comparisons at finer resolution. Sensitivities are scenarios and need not be independent.

## Results

In a straight synthetic pulse with 6 square metres per second of physical dispersion, apparent additional spread at 30 m resolution was 0.43 with the limited transport scheme and 5.20 with first-order transport.

For the raw-current field case, reducing cell size from 30 to 15 m changed August curve error by 1.6 minutes. A 10% decrease in the point speeds changed it by more than an hour.

## Physics

Source treatment, boundaries and discretization can all affect apparent width. The synthetic comparison reports their combined effect.

## Prediction

The largest measured sensitivities concerned velocity support. Coefficient differences of a minute or less were unresolved.

## Decision

Retain the fine-grid comparison and reject tiny calibration claims.

## Limitations

Historical 1965 tracer experiments in the lower Green–Duwamish. Compare reconstructed methods under specified input support only. Do not relabel late observations as issued forecasts or count the same river releases in two publications as separate observations. Preserve prior studies. No operational change.

Two measured river releases with shared stations. Velocities and levels include endpoint assumptions. The shapes are normalized reconstructions from plotted point measurements. Test conditions can differ substantially from a section-wide signal.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_dye.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/green-dye-stability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/green-dye-stability-20261229.json)
