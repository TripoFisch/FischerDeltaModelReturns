# Particle timestep sensitivity: internal processes dominate the exchange effect

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/particle-timestep-20261205.html) · Coupling and restart · 2026-12-05 · completed

The original 24-case timestep screen fails12 of 72 fraction checks in both control and E3. Four additional fixed cases show that holding model exchange at five minutes leaves the main sensitivity intact. Internal advection and stochastic storage/routing need further validation; no production timestep changed.

## Question

Does large long-horizon particle sensitivity arise primarily from internal transport updates or from the timing of transfers between models?

## Method

Retain the original 24 cases: four fixed release sites, control and rejected E3,60/30/15-second caller steps,4,096 coincident equal-unit parcels, phase 0, seed 2027, zero spatial diffusion, storage enabled and336-hour fields. Caller refinement changes both internal integration and Region exchange.

Freeze a four-case isolation before outcomes: Chipps and deep Richmond control, internal MAX_DT 30/15 seconds, Region exchange held300 seconds. Change only the shared MAX_DT constant in two isolated research source copies; preserve native-i6 and production.

Reuse exact60/300 controls and the prior60/60,30/30,15/15 cases. Verify specifications differ only by the declared integration override, plus binary/output identities and complete hourly mass/handoff ledgers.

Compare internal 60/30/15 at fixed exchange 300 and exchange 300 versus the internal step at each fixed inner setting. Retain every fraction curve, handed-mass change and72/168/336-hour panel. No timestep is selected by greater flushing.

## Measured

Original24 cases:8,064 hourly ledgers and72 declared fraction screens, including all failed and shared control/E3 screens.

Isolation: four new plus eight reused exact controls,4,032 hourly ledgers, nine fraction curves, gross handoff mass, first hourly exits/handoffs and Bay x-position quantiles.

Independent existing-log localization before first handoff, complete source/spec/output hashes, bounded resources and preserved execution/test failures.

## Results

The original 24 screen fails12 of 72 fraction checks with the same failures in control and E3. Mass closes and no join mass is lost; conservation does not establish trajectory convergence.

At fixed exchange 300, Chipps internal 30-to 15 refinement changes mean Delta occupancy10.2449 percentage points, with 97.0947 maximum and97.0703 day7 difference. Changing exchange alone changes the mean by 0.9261 points at internal 30 and0.5508 at internal 15; brief differences still reach46.68 and22.92 points.

Richmond internal 30-to 15 refinement retains an8.0357-point mean outside-Gate inventory difference at fixed exchange 300. Exchange-only refinement changes none of its scored fraction curves at any of the three inner steps.

First Bay handoffs remain142 h/192 h for Chipps30/15, and absent/332 h for Richmond30/15, independent of exchange choice. The independent audit places Richmond separation before any handoff: x differences0.086 m at 48 h,2.91 m at 72 h,2.01 km at 168 h and13.90 km before handoff at 305 h.

All 12 isolation/comparison cases retain4,032 complete hourly ledgers with no lost/unsupported join mass. The four new cases and two cached builds finish in145 seconds wall,251.613187 CPU seconds,226,193,408 bytes peak memory under 2 CPU/6 GiB/zero-swap limits.

## Physics

The numerical mass ledger is complete, but long particle paths and inventory fractions are not converged on this screen. Fixing exchange cadence does not resolve the main difference. Internal MAX_DT affects advection and stochastic storage/routing, so the result does not prove a specific ODE integrator defect. The specific internal cause remains unresolved.

## Prediction

No observed spill accuracy, probabilistic forecast improvement or reliable14-day particle-path claim follows. The dates/sites and point-release cohorts are reused development evidence.

## Decision

Keep production settings unchanged. Prioritize manufactured shoreline/reflection trajectory tests, storage hazard and routing-distribution checks across steps, then matched positive-diffusion ensembles and short-window phase/spatial-displacement diagnostics. Do not tune for faster flushing.

## Limitations

Zero spatial diffusivity still permits random junction routing, pool exits and marsh storage. Same seeds do not couple random event paths across different step counts.

Richmond has identical recorded x quantiles, but full two-dimensional co-location was not logged. Crossing a sharp inventory boundary can move a point-release cohort from 0 to 100 percent. Inventory differences are not directly environmental probability errors; long position separation remains material.

Existing x-position differences are one coordinate, not full two-dimensional displacement. No unique internal mechanism is proved by this experiment.

The four-case L-shaped comparison is a bounded isolation, not a full factorial ensemble or independent validation event. All original and new failed screens remain visible.

Launcher acknowledgement timed out after30 seconds while the bounded systemd service continued normally; it was not relaunched. An initial test import failed collection and was corrected without changing model or scoring logic; the two final tests pass.

## Reproduction

Run python -m tools.validation.particle_step_isolation.run RESEARCH_ROOT NEW_RUN_OUTPUT, then python -m tools.validation.particle_step_isolation.score RESEARCH_ROOT NEW_RUN_OUTPUT NEW_SCORE_OUTPUT. Frozen plan hash c1db7136ef3c7868a76aae907ac682c97ae1269b097bd75d802e32bfaae11d53.

Extract both linked evidence archives into one directory. The manifest verifies81 combined files containing raw new/reused and original 24-case logs, specifications, source manifests, frozen run/scorer source and execution receipts. Every byte was rechecked after packaging.

Run python -m pytest tools/validation/particle_step_isolation/test_score.py -q. No production source constant changes are part of this experiment.

## Record history

- 2026-12-05 · Notebook written after the completed original24 screen and four-case isolation, retaining the isolation plan frozen before its outcomes. No scientific cases, thresholds or production settings changed after scoring.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/particle-timestep-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/particle-timestep-20261205.json)
