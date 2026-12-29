# Is the estimated change local to a meter, or shared with other cross sections?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-phase-isolation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Almost all the demand at Dead Horse Cut came from trying to correct the Rio Vista phase.

## Question

An apparent phase delay of a broad tide at Rio Vista might require circulation that cannot fit a narrow bypass. Is the cost from one input?

## Method

Use one gauge at a time. Separate the full mean-preserving response into its in-phase and derivative terms at each location. Also treat all four as constrained, removing one at a time. Map velocities and forcing demands in channel 333 and the rest of the network. Keep this diagnostic, without varying the projections to score better.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Also require zero time-integrated change within roundoff on each branch including the last partial cycle, a zero result with no forcing and no new transfer through gates or pumps. Always treat this as a diagnostic inverse problem until a full water and momentum solve verifies it.

## Results

With channel 430 alone the maximum required additional velocity at 333 was 3.685 m/s. Omitting 430 reduced the maximum to 0.055. Omitting any one of the other locations still required over 3.68.

Channel 430’s derivative term alone required 3.635 m/s versus 0.352 for the in-phase part. With any of the other three gauges alone the full demand at 333 never exceeded 0.054 m/s.

## Physics

A phase adjustment to the large Sacramento flow creates a large artificial return path if storage has to stay fixed.

## Prediction

This diagnoses an inference error. It does not establish that the cut itself causes the Rio Vista mismatch.

## Decision

Prioritize dynamic storage and verify what is actually connected along the cut.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-phase-isolation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-phase-isolation-20261229.json)
