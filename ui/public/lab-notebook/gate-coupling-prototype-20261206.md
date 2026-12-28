# Layered Gate prototype: salt repair, conservative coupling and unresolved grid sensitivity

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-coupling-prototype-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

The layered solver no longer creates salt in two donor-exhaustion controls. A finite-storage Bay–strait–coast experiment now completes its 31-case matrix after a boundary-guess repair, with all earlier successful cases unchanged. Grid and timestep tests expose limits that must be resolved before a real Gate replacement.

## Question

Can the layered solver exchange water, salt and passive dye with responsive finite storage on both sides, and do depth, grid and timestep choices give stable transport?

## Method

Freeze 31 synthetic cases before running: 1/2/4/8 layers, still and stratified water, reversing forcing, top/bottom dissolved releases, mixing, timestep, grid and coupling tolerance controls.

Compare the installed legacy transport with the new shared donor-budget calculation; retain raw inventories and signed external forcing plus gross port/layer transfers.

Run isolated jobs on compute under the research resource caps. Independently audit accepted transfers and inventories, checkpoint continuation, failures and rollback.

After the first results, freeze separate finer-step/grid and smaller-Courant controls. Diagnose the failed density case, test a bounded intermediate-guess correction, and repeat every original and first-refinement case.

## Measured

The original matrix completed 30 of 31 cases; its two-layer density run refused a negative candidate dye inventory at 4,380 s and restored its state.

After the safeguard, all 31 original and six refinement cases complete. Independent comparison confirms every common array in all 36 previously completed cases is bitwise unchanged, including the anomalous fine-grid case.

The original/follow-up runs retain all raw witnesses and separate plans; final compute checks pass 45 Python tests, while native verification passed 15 optimized Rust tests and strict lint checks.

## Results

In two controls initially holding 100 PSU m³, legacy transport exported 125 and 140; the shared donor budget exports 100 in both with zero unexplained residual. Salt content is salinity times volume, not kilograms of salt.

The failed density case drew dye from an actually dye-empty Bay layer through an intermediate positive endpoint guess. Retracting only that guess and reevaluating resolves it with one changed component. Accepted transfers, strict positivity, four convergence tolerances, iteration limit and rollback remain intact.

At four layers and 15 s coupling, final coastal dye from the same 100 kg release falls from 13.8208 to 6.4754 to 1.8786 kg on 500, 250 and 125 m cells. Spatial transport is not converged.

On 125 m cells, the 30 s / Courant 0.7 run has anomalous carrier currents and 7.1914 kg coastal dye. Smaller coupling steps or Courant 0.35 give about 1.879–1.881 kg. The original nonmonotone response remains in the record.

Opposing layer flows and top/bottom-release differences occur, but more layers do not show a monotone improvement. The columns and external withdrawal are explicit synthetic controls, not real regional hydraulics.

## Physics

The donor-budget correction and reciprocal accepted transfers are directly tested. The bounded scalar-guess safeguard prevents a false source without clipping accepted inventories. The new experiment remains isothermal, single-stack and finite-storage; spatial advection and timestep behavior still need work.

## Prediction

No new observed current, salinity or real spill score was performed. Synthetic dye results do not establish more accurate Golden Gate flushing or justify replacing the published Bay/coast fields.

## Decision

Retain the conservation repair, tracer API and tested research interface. Next isolate and improve spatial transport and the timestep interaction while preparing real Gate cuts, geometry and layer-overlap maps from the retained historical fields. Keep the regional replacement in research.

## Limitations

Finite Bay/coast columns have storage feedback but no regional momentum, lateral circulation or heat budget. The production Bay and coastal carriers are unchanged.

Ports match layer identities and initial interfaces, not arbitrary evolving physical-depth meshes. General conservative overlap mapping is still missing.

Passive dissolved dye does not represent floating material, settling or bed-bound pollution. Gross crossings are not unique exported/returned mass or probabilities.

The repeated matrices are numerical controls rather than independent field events. Numerical budget closure, completion, spatial accuracy and measured predictive skill are separate outcomes.

## Reproduction

Run python tools/validation/gate_coupling_prototype/reproduce.py to verify hashes, reconstruct all archived witnesses and independently audit each complete declared cohort offline.

Use --extract-to NEW_DIRECTORY to retain all raw matrices, failed trials, source archives, review scripts and execution receipts. Each compressed fragment and archive member has its own SHA-256.

Run the current run.py into a new output directory with a newly built extension; select a follow-up with --plan. Exact source archives identify each historical run, so a future working-tree run remains a distinct experiment.

## Record history

- 2026-12-06 · Completed the first conservative layered Gate prototype and retained the original density failure, its guarded correction, all grid/timestep controls and independent audits. No production Gate/coast carrier changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-coupling-prototype-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-coupling-prototype-20261206.json)
