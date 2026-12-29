# Does learning tides at one meter help a different meter in the same network?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-loop-neighbor-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The four-meter flow correction does not predict a missing meter.

## Question

A four-meter projection can correct its own training sites by construction. Is the propagation observable elsewhere?

## Method

Remove one flow meter constraint at a time from both kinetic energy projections at all six starts. Retain the actual model inputs and preceding meter-independent states. Compare the held-out velocity direction, local discharge, and net exchange with the original unmodified solution. Compute distance of direct connection and share of induced variation arriving at the omitted section. This is a water-only diagnostic. Do not evaluate a salinity claim using these water predictions.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds. Also require zero time-integrated change within roundoff on each branch including the last partial cycle, a zero result with no forcing and no new transfer through gates or pumps. Always treat this as a diagnostic inverse problem until a full water and momentum solve verifies it.

## Results

The nearest two cross sections on the channel graph were about 8.25 km apart. Estimated flow using only the other three sites raised error from 265.82 to 271.99 m³/s for amplitude and 295.78 for timing as well.

The timing projection improved only four of 24 omitted comparisons, lost by more than 5% in twelve, and reduced correct direction from 94.11% to 91.24%. The amplitude case improved fifteen yet recorded five losses above 5%.

## Physics

Sharing water through linked channels does not mean phase errors are shared.

## Prediction

Correcting meters used in a fit exaggerates the value elsewhere.

## Decision

Reject this way of borrowing a tide between sites.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-loop-neighbor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-loop-neighbor-20261229.json)
