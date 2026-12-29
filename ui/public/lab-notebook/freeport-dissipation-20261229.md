# Will hydraulic resistance send the induced current around the narrow branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-dissipation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Adding friction moves the excessive current to another channel.

## Question

A minimum-energy current can still accelerate a small channel excessively. Can friction and inertia cost together give a more credible return flow?

## Method

Use the preceding tidal day mean wetted area and median absolute discharge to linearize Manning resistance around the background state. Add the equivalent inertial term at the M2 frequency. Test that hydraulic impedance and a separate minimum velocity norm weighted by path length. Include a soft phase constraint on the hydraulic alternative and repeat the hard-constraint screen. Keep the same rank, energy and storage checks.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Also require zero time-integrated change within roundoff on each branch including the last partial cycle, a zero result with no forcing and no new transfer through gates or pumps. Always treat this as a diagnostic inverse problem until a full water and momentum solve verifies it.

## Results

Friction plus inertia required up to 2.84 m/s extra. Minimizing a length-weighted velocity norm required up to 3.06. Neither cleared any start. The largest response could shift from 333 to 332 or 365.

A combined pressure and observation penalty cleared only two starts in six and still needed up to 1.42 m/s. The apparent in-sample meter improvement from 265.82 to 171.65 m³/s cannot support a flow change.

## Physics

The whole return path is constrained. Raising the cost on one narrow branch cannot create missing mobile storage.

## Prediction

No common physically admissible comparison for transport remains.

## Decision

Reject rerouting by friction cost alone.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-dissipation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-dissipation-20261229.json)
