# Layered Gate coupling experiment

This research prototype connects a layered strait solver to two finite, isothermal storage columns. It tests reciprocal transfers and feedback through water levels and concentrations. The columns are **not regional Bay or coastal momentum solvers**. Nothing here changes the published Golden Gate current field.

## What is implemented

- A passive dissolved tracer shares the native solver's accepted water transport and scalar exchange coefficients. It does not change density.
- Salt and dye use a common outgoing donor budget across all faces. Advection and dispersion cannot independently spend the same finite inventory.
- Native reports retain integrated water, salt-content and dye transfers by port and layer, separately for inflow and outflow. Salt content is practical salinity times volume (PSU m³), not kilograms of salt.
- The finite columns receive the exact opposite accepted transfers. External water and its carried salt/dye have their own signed ledger.
- Iteration must satisfy level, interface, salinity and dye concentration tolerances. Unsuccessful steps restore every owner and the accepted clock; there is no residual carry or automatic smaller-step retry.
- Native save/restore/fork preserve in-memory state, including momentum and tracer. They are not serialized restart files.

The Python `advance` signature and its three-element return shape remain available through the corrected numerical path. `advance_transport` adds a six-quantity port ledger and its layer-resolved counterpart. Native `set_still`/`set_cell` validate inputs and clear tracer; Rust callers handle their `Result`. Native advance itself is not a transaction for arbitrary runtime failures; the research coupler supplies rollback.

## Experiment and evidence

`plan.json` freezes the initial 31 cases before execution. `plan-refinement.json` is a separate follow-up declared after those results were visible. Original failed trials remain in the evidence. `RESULTS.md` reports completed and failed cases separately from accounting checks, and distinguishes numerical sensitivity from observational accuracy.

The full witnesses contain raw Gate and basin inventories, integrated exchanges, clocks, residuals, face velocities and flows. `audit.py` is independent of both the producer and native solver. It reconstructs budgets, checks positivity and reciprocal ownership, verifies declared horizons, and checks moving/reversing in-memory continuations. A passing evidence audit does **not** imply every simulation completed.

```sh
# Reconstruct and audit retained evidence, no native build or network required:
python tools/validation/gate_coupling_prototype/reproduce.py
# Run current numerical code into a NEW directory with a freshly built extension:
python tools/validation/gate_coupling_prototype/run.py NEW_OUTPUT
python tools/validation/gate_coupling_prototype/run.py NEW_REFINEMENT --plan tools/validation/gate_coupling_prototype/plan-refinement.json
python tools/validation/gate_coupling_prototype/audit.py NEW_OUTPUT
# Tests must use the new extension; CI asserts the API before running them:
python -m pytest --import-mode=importlib tools/validation/gate_coupling_prototype
```

The frozen source archives and execution receipts identify the exact code used for each retained run. A future run of the current working tree is a new experiment, not a reproduction of an old binary merely because its plan is unchanged. Compute runs use isolated source and extension directories under the research slice; the installed runtime is unchanged.

## Limits and next work

These interfaces match layer identities and initial interfaces. Their evolving physical interfaces can differ; there is no overlap remapper between unrelated vertical meshes. The port ledger exposes horizontal boundary exchange, not all internal vertical transfers. Its scalar in/out values combine signed advection and dispersion within each substep/layer; the frozen matrix sets dispersion to zero.

One stack cannot resolve north/south circulation, headland eddies or transverse momentum. This is isothermal and has no heat ledger, floating-material windage, settling, bed inventory or wet/dry finite-column treatment. The homogeneous tide runs deliberately do not prescribe horizontal mixing; transport refinement must precede a plume claim. More layers alone cannot cure spatial diffusion.

The next stage needs two explicit Gate cuts, parent-cell removal and ownership, real bathymetry/datum treatment, conservative wet-face/layer overlap, initialization/spin-up and matched observation operators. See [the design](../../../docs/design/gate-strait-coast.md) and [retained input inventory](../gate_coastal_intake/README.md). A prescribed historical-boundary diagnostic is useful, but genuine two-way replacement also needs responsive regional parent hydraulics.
