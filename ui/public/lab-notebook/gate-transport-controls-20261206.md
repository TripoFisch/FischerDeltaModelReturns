# Gate transport controls: separating numerical spreading from mixing

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-transport-controls-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

All 24 prescribed-current controls conserve dye and match the production donor-cell scheme, but reveal strong artificial spreading. Refining the grid helps; reducing the transport timestep at fixed grid makes the spreading worse. A separate hydraulic oscillation remains unresolved.

## Question

How much spreading does the donor-cell transport scheme introduce by itself, and is the anomalous fine-grid tidal run instead associated with a change in its calculated carrier flow?

## Method

Freeze a bounded set of periodic-channel controls before running them: constant and reversing currents, coflow and opposing layer currents, three grid spacings and two advective Courant numbers. Use both smooth and discontinuous tracer profiles, preserving physical domain and initial cell-average definitions.

Drive the production scalar-update kernel through a private test seam. Prescribe the carrier explicitly; do not describe a momentum-solving hydraulic run as a fixed-velocity experiment. Disable explicit dispersion and vertical exchange in the first matrix.

Independently score raw snapshots against analytic transport and the discrete donor-cell recurrence. Check mass, positivity, shape error and Fourier amplitude/phase on the periodic domain. Keep transport controls separate from the earlier coupled hydraulic replay.

Inspect the already retained 125 m hydraulic witnesses at different exchange steps and native Courant numbers for the onset and spatial structure of their divergence. This reused evidence is diagnostic, not a newly independent event.

## Measured

24 cases with two tracer profiles each: constant/reversing carrier, coflow/opposing layers, 500/250/125 m cells and advective Courant 0.002/0.2. Every case retains representative per-layer accepted discharge and native uniformity diagnostics, step clocks and nine common raw inventory snapshots.

Independent analytic cell-average and discrete Fourier checks: 2,038,904 scalar checks pass. Maximum discrete-recurrence error is 5.57e-13 kg/cell; per-layer dye drift is 1.98e-12 kg. Water volume is unchanged, and prescribed/accepted face transfers are identical.

17 native layered tests and strict Clippy pass. Three coupled hydraulic replays preserve all five NPZ files exactly: 7,424,032 scientific array bytes. Fourteen independent scorer tests pass.

A separate post hoc analysis reconstructs 18 previously published hydraulic witnesses; it does not create new independent physical events.

## Results

For reversing flow, the exact one-cycle solution restores the original 1 km dye patch. At Courant 0.002, the computed fraction outside that original support is 69.19%, 60.08% and 48.31% for 500, 250 and 125 m cells. At 125 m, 29.26% is even beyond a further 250 m buffer at each end.

All 32 spatial comparisons improve with finer cells, but all 48 fixed-grid timestep comparisons spread more at the smaller timestep. This agrees with donor-cell numerical diffusion; it is not permission to enlarge hydraulic timesteps.

Opposing layers preserve their individual inventories and displacements. Returning the dye centroid is insufficient: the plume shape remains substantially wrong even when mass and centroid are correct.

The prior fine-grid hydraulic anomaly has an alternating temporal and spatial error pattern: one inspected top-layer face changes velocity sign 47 times while the reference changes once. The native substep count alone does not explain it. Its cause is not yet established.

The transport-kernel extraction changes no numerical operation order; three preceding coupled replays are byte-identical. No new regional current, dye or forecast improvement has been measured.

## Physics

The experiment separates conservative accounting from spatial accuracy. Production donor-cell transport passes its exact discrete control while still smearing dye. Momentum is deliberately bypassed in these controls; hydraulic stability requires a separate investigation.

## Prediction

No observations or forecasts were scored. These controls identify an implementation limitation; they do not establish a better Golden Gate or Columbia prediction.

## Decision

Retain the private test seam, frozen controls, independent scorer and all failed-accuracy evidence. Next evaluate a bounded higher-order transport candidate against these controls and the complete coupled matrix, while investigating the hydraulic oscillation separately. Keep production transport settings unchanged.

## Limitations

Prescribed currents remove momentum and boundary iteration from the scalar test; success cannot validate the complete coupled solver.

Opposing depth layers on a channel ring do not resolve north-south structure at the actual Gate.

The solver's dispersion parameter is a mixing length, not a fixed diffusivity. Under an unlimited uniform carrier its effective diffusivity is that length times absolute speed; explicit dispersion is zero in the first controls.

The separately proposed higher-order transport candidate has not been implemented or tested. No production regional carrier is replaced.

The numerical-control profiles are periodic and synthetic. Their support and wrapped moments must not be interpreted as a real open-coast flushing experiment.

## Reproduction

Run python tools/validation/gate_transport_controls/reproduce.py to verify every package file, reconstruct the raw archives, independently rescore all 24 cases and compare the three replays to the preceding public evidence.

Add --hydraulics to reconstruct the 18 earlier hydraulic witnesses and repeat the oscillation analysis. The previous experiment archive is read without modification.

Run python -m pytest --import-mode=importlib tools/validation/gate_transport_controls -q. Native reproduction and the exact executed source archive are described in README.md. Later annotation-only edits are separately recorded.

## Record history

- 2026-12-06 · Started the numerical-control record before the new matrix results were examined. The preceding prototype is deployed from main a73aa097d48638a247a95ce3c27a9c4bb7ff8df9; this research does not replace the production Gate carrier.
- 2026-12-06 · Completed the frozen 24-case experiment on isolated compute (2 CPU equivalents, 6 GiB, zero swap). Published complete controls, actual compiled source, independent scores, refactor parity and the separate prior-witness hydraulic analysis. No observed skill claim or production transport change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-transport-controls-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-transport-controls-20261206.json)
