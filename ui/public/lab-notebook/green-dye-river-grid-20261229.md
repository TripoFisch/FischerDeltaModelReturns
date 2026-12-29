# Does a promising tide correction last at a finer scale?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/green-dye-river-grid-20261229.html) · Duwamish measured reversals · 2026-12-29 · completed

The strongest sensitivities came from hydraulic assumptions rather than mesh size.

## Question

Can uncertainty in surveyed volumes and calibration overturn any apparent field gain?

## Method

Freeze the families of velocity and tide reconstruction. Compare multiple uncertainty assumptions and a finer mesh, report station-level gains and losses, censored tails and numerical diagnostics. Reject unsupported frequency or transfer claims.

## Measured

Require smaller timing and curve errors at the actual sites and times, reliable tidal direction, complete mass accounting and resolution stability. One successful estuarine passage or unmeasured input cannot justify a Bay model change. No date-specific fitting to downstream concentration.

## Results

Mean curve error of the nominal depth projection was 47.1 minutes on both 30 and 15 m meshes in August and 25.7 versus 25.5 minutes in September.

Reducing the assumed relative speed uncertainty by half implied speeds above 1.8 m/s. The physical screen stopped both trials. Tightening the volume assumption lost one observed passage per tide.

## Physics

The best-fitting section volumes were not precise observations. Forcing agreement with the current meters can produce implausible flow.

## Prediction

A fine grid cannot resolve uncertain measurement support or correct a missing upstream signal.

## Decision

Retain failed estimates and reject selection by numerical agreement alone.

## Limitations

Historical 1965 tracer experiments in the lower Green–Duwamish. Compare reconstructed methods under specified input support only. Do not relabel late observations as issued forecasts or count the same river releases in two publications as separate observations. Preserve prior studies. No operational change.

Two measured river releases with shared stations. Velocities and levels include endpoint assumptions. The shapes are normalized reconstructions from plotted point measurements. Test conditions can differ substantially from a section-wide signal.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_dye.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/green-dye-river-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/green-dye-river-grid-20261229.json)
