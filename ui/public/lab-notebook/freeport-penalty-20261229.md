# Can a meter adjust a loop without forcing all of the recorded lag into it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-penalty-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Softening the measurements protects flow but fails several salt checks.

## Question

Imposing every inferred phase response demanded an extra 2.26 to 3.69 m/s in channel 333. What if an uncertain measurement is allowed to disagree?

## Method

Replace hard phase constraints with an observation-error penalty. Against the kinetic energy objective compare (1) one network self-response of slack, (2) four self-responses of slack, and (3) an independent comparison using the local channel inertia instead of loop response. Keep all three, the degree of fit, implied head and signed displacement. Require the previous velocity cap before evaluating tracer movement.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Also require zero time-integrated change within roundoff on each branch including the last partial cycle, a zero result with no forcing and no new transfer through gates or pumps. Always treat this as a diagnostic inverse problem until a full water and momentum solve verifies it.

## Results

Relaxing the constraint by one network response passed the speed test once in six. Four responses of slack and a penalty based on local channel inertia passed six each and improved discharge at all 24 site-starts to 226.22 and 245.40 m³/s from 265.82.

Those two still lost 69 and 13 salt windows by more than 5%. Strict QUAL wins changed from 10 of 15 to 9 and 10, at 608.97 and 610.08 µS/cm against 616.17. Beating the last reading rose by one from 96 of 231 only for the inertia penalty.

## Physics

Reducing the load on the network avoids some physically impossible currents without correcting where the residual water goes.

## Prediction

Small improvements in mean error leave unacceptable local losses.

## Decision

Keep both alternatives out of the transport model.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-penalty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-penalty-20261229.json)
