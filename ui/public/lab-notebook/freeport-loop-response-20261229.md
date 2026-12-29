# Can locally inferred tidal currents propagate along real open channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-loop-response-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Correcting tide size at four gauges through closed water loops makes the salt field worse.

## Question

A global salt correction cannot reproduce a local tidal distortion. Would a closed set of currents compatible with all nodal water budgets improve conditions away from a meter?

## Method

Project the full-volume-preserving amplitude correction at all four observed sections into the cycle space of the native open-channel graph. Minimize incremental kinetic energy using surveyed channel length and the previous day's mean wetted area. Use a time-invariant projector. Independently compare an adjustment respecting the meter exactly whenever the basis is full rank, a half correction and an inertial penalty. No residual water source or independent change in pumping, sections or initial state. Check every face and integrated water. Recompute salt with the same control, active channels and same observation times. Stop if the projected currents are hydraulically unreasonable.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Also require zero time-integrated change within roundoff on each branch including the last partial cycle, a zero result with no forcing and no new transfer through gates or pumps. Always treat this as a diagnostic inverse problem until a full water and momentum solve verifies it.

## Results

The 91 independent loops supported all four constraints. The unforced test reproduced the baseline. Full, half and inertia-penalized changes took mean discharge error from 265.82 to 217.24, 235.66 and 237.28 m³/s respectively.

The three alternatives created 241, 150 and 144 conductivity losses above 5% across site and period checks. In the strict DSM2 QUAL comparison Sturgeon won 8, 10 and 10 of 15 versus 10 originally. Mean error was 633.35, 618.78 and 617.73 against DSM2 at 616.17 µS/cm.

## Physics

A return path can balance the water while reversing which source supplies a tidal channel.

## Prediction

No option cleared both the flow and salt requirements.

## Decision

Reject forced tidal amplitudes in the transport solver.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-loop-response-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-loop-response-20261229.json)
