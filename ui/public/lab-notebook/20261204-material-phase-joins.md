# Keeping dissolved and sediment-bound material distinct at model joins

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-material-phase-joins.html) · Coupling and restart · 2026-12-04 · completed

A transport handoff could preserve total mass while losing whether the pollutant was dissolved or attached to sediment. Supported network transfers now preserve that identity. Unsupported receivers explicitly report the unmodeled mass instead of silently treating it as dissolved.

## Question

Can material cross regional interfaces repeatedly without changing phase, losing mass or moving bed inventory as suspended material?

## Method

Retrospective notebook write-up of a completed implementation and regression experiment; this page is not a newly preregistered field trial.

Carry the bound-phase flag together with parcel origin, timing, weathering and companion state through supported network handoffs.

Require the receiving network's settling, hydraulic, bed and erosion inputs for bound transport. Leave material on the bed when resuspension inputs are unavailable.

For a mesh or network lacking the required receiving physics, account for unsupported mass once in a separate diagnostic and make the calculation explicitly incomplete.

Test repeated transfers of a mixed dissolved/bound release, cut entry and exit, unsupported receivers and stationary bed material.

## Measured

Dissolved mass, bound mass, total accounted mass and parcel identity across repeated joins.

Unsupported-phase mass versus missing-geometric-connection mass, avoiding double counting.

Bed immobility without scour and explicit incomplete-run behavior in Python and WebAssembly bindings.

## Results

Supported repeated network crossings preserve both dissolved and bound mass and retain the originating parcel state.

A receiver lacking sediment physics no longer silently relabels bound pollution as dissolved. Its mass is retained in the accounting as unmodeled, and wrapper stepping reports the incomplete calculation.

Bed material does not cross a join as suspended material merely because scour inputs are missing.

The original tranche passed 199 native Rust tests and its binding checks; these are numerical and interface checks, not observations of a real spill.

## Physics

This repairs a physical state contract: chemical phase and carrier history must survive a supported transfer. Explicitly censored mass is still an unknown fate, not removal, deposition or safe export.

## Prediction

No field forecast improvement was measured. The coastal mesh still lacks the sediment settling, resuspension and bed compartments required for a complete bound-pollutant forecast.

## Decision

Keep the phase-preserving transfer and capability guard. Require explicit settling, resuspension and bed budgets before supporting bound material in another solver.

## Limitations

This is parcel-state continuity, not two-way hydraulic feedback or a conservative coupled ambient water, salt and heat solver.

Availability is checked at receipt; it does not certify future sediment-input coverage.

Bedload movement and evolving sorption/desorption are outside this change. The existing release partition remains a one-time split.

## Reproduction

Run cargo test -p fdmr-compute and compile the Python and WebAssembly bindings in the tested environment.

Inspect the network/region regression tests and the published supported-interface contract.

## Record history

- 2026-12-04 · Retrospective public-notebook write-up of the December 4 completed repair and tests; no new field result or preregistration is implied.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-material-phase-joins.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-material-phase-joins.json)
