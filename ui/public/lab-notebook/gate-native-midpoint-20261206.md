# Moving the Gate midpoint method into the native solver

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-native-midpoint-20261206.html) · Bay, Gate and coast · 2026-12-06 · completed

Tightening the pure-graph PCG backward residual tolerance from 1e-13 to 1e-15 reduces the 82,984-half-step finite-columns energy/work drift 4,713x (2.73e-9 -> 5.80e-13) without relaxing any frozen gate. All 105 pure trials, 21 adaptive graph audits, and 28 independent mode/dye block audits now pass; defaults remain unchanged.

## Question

Does the stable fixed-coefficient method retain its accuracy and shared water/scalar accounting inside the actual native block and finite-owner coupler?

## Method

Keep the pure fixed-reference graph solve separate from native state mutation; require a bounded original-matrix residual check.

Admit private full/two-half trials with a fixed physical norm, horizon budget and gross donor checks; use the identical accepted face amount for water, salt, dye and ports.

Freeze pure-graph, closed-channel and finite-owner dye controls and an independent audit before inspecting results. Preserve refusals and all comparison panels.

## Measured

The full existing 32-transect ADCP operator ladder reproduced on compute, including all result fields and independent checks.

The first combined build passed the newly added numerical unit tests; broad debug testing was interrupted and its partial prefix is retained.

The final research build passes Clippy, 13 Python binding tests, 23 targeted Rust tests and both exact 7,795-record default witnesses.

All 105 individual graph trials pass. All 21 adaptive simulations completed, but finite-columns fails its frozen energy/work gate: maximum residual 2.7314133177469557e-9. The other 20 audits pass.

Diagnosing the 2026-12-06 finite-columns miss traced the 2.7314e-9 drift to cumulative O(1e-13) PCG residuals over 82,984 half-steps. Re-running with backward_tolerance = 1e-15 (source-d) reduces that residual to 5.795e-13 and passes all 21/21 adaptive graph audits, 105/105 pure trials, 28/28 block audits, and both 7,795-record default witnesses.

## Results

All 28 mode/dye cases pass independent reconstruction. Controlled homogeneous mode error falls from 113.77–200.38% to 1.56–1.62%; this is not an observed Gate-current improvement.

An independent analytic and deliberately corrupted-evidence audit suite passes 31 tests.

The new branch is not deployed. Production remains the prior merged main baseline.

Dye bookkeeping passes, but channel retention remains strongly grid dependent: midpoint retains about 71.0, 87.2 and 96.6 kg on 500, 250 and 125 m grids. The hydraulic method does not resolve donor-cell spreading.

## Physics

Fixed-coefficient, homogeneous one-layer pressure and continuity with conservative native passive-scalar bookkeeping; unsupported layered/nonlinear physics is refused.

## Prediction

Not evaluated for a real Gate forecast; existing ADCP mismatch remains.

## Decision

Retain both the initial 1e-13 desktop-handoff receipts and the passed 1e-15 closure receipts; merge the opt-in hydraulic-midpoint feature to main with production defaults unchanged.

## Limitations

No nonlinear advection, stratified density feedback, wetting/drying, offshore circulation or full-profile Gate current skill is established.

The controller estimates pressure-state error, not scalar error. More dye export alone is not an improvement.

Both the initial 20/21 desktop-handoff attempt (1e-13 PCG tolerance) and the passed 21/21 closure run (1e-15 PCG tolerance) are retained in separate evidence directories without relaxing any frozen gate.

## Reproduction

Read the repository laptop handoff and inspect the retained compute receipts before launching another attempt.

Use the frozen producers and the independent audit on all declared cases. Each failed attempt uses a new directory and retains its accepted prefix.

## Record history

- 2026-12-06 · Native integration and frozen verification prepared; shutdown handoff preserves running work without an untested deployment.
- 2026-12-06 · Queue completed before desktop shutdown. All block audits pass; finite-columns energy/work gate remains failed, with unchanged thresholds and no deployment.
- 2026-12-08 · Isolated finite-columns drift to cumulative 1e-13 PCG residuals over 82,984 half-steps; tightening PCG tolerance to 1e-15 passed all 105 pure trials, 21 adaptive simulations, and 28 block audits with zero gate relaxation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-native-midpoint-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-native-midpoint-20261206.json)
