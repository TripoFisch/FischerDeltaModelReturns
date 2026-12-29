# Do apparent tide improvements require impossible energy or velocities?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-loop-cost-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The extra head for a phase correction can exceed five meters.

## Question

A conservative projection need not be dynamically consistent. What does the model have to supply to enforce an observed response?

## Method

Check the acceleration and friction head corresponding to every projected circulation. Estimate the minimum additional energy and maximum branch current relative to cross-sectional support. Separate restriction at open channels, artificial connection across a gate, local velocities, and tension between a closed water ledger and an open momentum ledger. Report energy per tide and affected reach. Retain every test even if a velocity or solver screen stops transport.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Also require zero time-integrated change within roundoff on each branch including the last partial cycle, a zero result with no forcing and no new transfer through gates or pumps. Always treat this as a diagnostic inverse problem until a full water and momentum solve verifies it.

## Results

On six launches the largest extra acceleration plus friction head was 5.60 m for the full flow response and 5.62 m with daily closure. The maximum integrated absolute work per 25 h was about 2.51 trillion joules for each.

Amplitude alone cost up to 0.74 m of additional head and 390 billion joules per 25 hours. Penalizing inertia brought that to 0.29 m and 170 billion joules. Zero forcing produced zero velocity increment.

## Physics

These are additional pressure and absolute work estimates using linear acceleration and nonlinear Manning drag. The work sums absolute local contributions and cannot be interpreted as net dissipation.

## Prediction

The mechanical check independently vetoes the large corrections.

## Decision

Retain the pressure ledger and take the fixed-volume assumption out of the next test.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-loop-cost-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-loop-cost-20261229.json)
