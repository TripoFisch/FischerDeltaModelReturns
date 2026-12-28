# Coastal water-budget recovery: solvable equations, unacceptable gradients

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-transport-feasibility-20261204.html) · Bay and coastal interfaces · 2026-12-04 · completed

A four-hour experiment satisfied exact cell and edge water-budget equations in double precision, but created velocity gradients 4.87–26.14 times the control maximum. It is rejected. The preceding E1 edge correction also remains experimental because it worsened local depth-transport continuity.

## Question

Can a minimum-energy nodal correction match each Bay/coast edge and preserve every coastal triangle's integrated water budget without generating sharp currents?

## Method

This development question was fixed at 2026-12-05 06:33:59 UTC, after the E1 radar and dye results were known. The SHA256 of the unchanged plan is 531058ca7455e7f1493d8072e57723f9b28f1f454aeb3d5fd75b6c40bfc5680f. It is a separate follow-up, not a retroactive selection of the original E1 candidate.

Use four fixed hours, indices 0, 72, 168 and 336 of the already exposed 21 November–5 December cohort. Start from the original section-corrected control, retain its water levels, and use each model's own depth and level at the shared boundary. No observation values select any settings.

Minimize the volume-lumped squared velocity increment subject to zero added integrated depth-transport divergence in every triangle, exact Bay discharge on each shared edge, and zero added exact flow on land edges. The outer-open flow is free to balance the transfer. This preserves existing control residuals rather than repairing the entire hydrodynamic field.

Use exact quadratic depth-times-velocity edge integration on both sides. Solve 2,338 constraint rows against 2,434 nodal velocity unknowns with mass whitening, row normalization and fixed LSMR tolerances. Retain all four results and inspect both float64 solutions and float32 output fields.

## Measured

Maximum absolute residual in the triangle, shared-edge and land-edge equations; fixed tolerance 0.01 cubic metres per second in both precision levels.

Maximum speed and triangle velocity-gradient norm relative to the same-hour control; fixed maximum ratio 2.0. Also record velocity increments, iteration counts, solver estimates and exact integrated boundary balance.

The earlier post-outcome E1 diagnostic measures triangle-mean divergence of H times velocity, not full continuity including the time derivative of water level. Identical levels make the difference between branches a valid added continuity residual.

## Results

All four double-precision solutions satisfy the transport constraints: maximum residuals are 0.000007628, 0.000009398, 0.000004849 and 0.000002192 cubic metres per second in hour-index order 0, 72, 168, 336.

After float32 serialization the maximum residuals are 0.011084, 0.009041, 0.006814 and 0.007252 cubic metres per second. Hour zero fails the unchanged 0.01 limit.

Maximum speed ratios are 2.01769, 3.05529, 1.51616 and 3.00833: only hour 168 passes. Maximum gradient ratios are 26.14293, 7.83170, 4.87431 and 11.33093: all four fail. Maximum added speeds range from 0.737 to 1.958 metres per second.

All four solves terminate normally after 3,730–3,795 iterations. The bounded job used 1.063 CPU seconds and 231.9 MiB peak memory. No full-cohort radar or dye test followed these failures.

The reason E1 adoption was reconsidered is material: area-weighted RMS depth-transport divergence increased 9.91%, and RMS in the 83 seam triangles increased 47.25%. Its midpoint edge budget was nearly balanced, but exact depth-times-velocity integration exposed an added boundary-flow RMS of 1,210.69 cubic metres per second, predominantly from land-edge covariance. That is approximately 0.176% of the large pre-existing net-boundary RMS, not an observed water-level drift or lost tracer mass.

## Physics

The equalities are feasible in double precision. Minimizing the declared lumped-mass-weighted increment norm in the current continuous nodal representation allows unacceptable sharp gradients. This is not an exact consistent-mass kinetic-energy integral. Exact edge bookkeeping alone is insufficient evidence of a locally consistent water field. Neither E1 nor this E2 construction is promoted.

## Prediction

No new predictive skill was tested. These four reused, retrospective hours provide numerical feasibility evidence only; they do not establish radar accuracy, spill timing, habitat accuracy or 14-day forecast ability.

## Decision

Do not promote E2. Reject this fixed construction and retain the stable production correction with strict support guards. Next design work should examine compatible face-flux or H(div) reconstruction and seam resolution, with a declared particle-transport interface. Do not fit a roughness parameter or relax these thresholds from the four outcomes.

## Limitations

Zero triangle-integrated added divergence is a cell budget constraint, not pointwise zero divergence. The baseline's existing residuals and water levels are retained.

The count of free unknowns and iterative condition estimates do not certify matrix rank or guarantee an acceptable velocity field. This failure does not prove that every possible continuous nodal reconstruction must fail.

The E1 diagnostic omits the water-level time derivative; its between-branch increment remains meaningful because both branches use identical levels. Its absolute divergence must not be described as measured environmental error.

All four hours were already exposed. There is no untouched holdout, issue-time availability control or new observed-event experiment here.

## Reproduction

Run python tools/validation/coastal_currents_e2/feasibility.py HROOT NEW_OUTPUT with the frozen E1 fields-h2 series and geometry. The expected series SHA256 is 300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c.

The source archive SHA256 is 0530e618f0341e2043d52f44b78c99f75e8791e3e817447ca37eaa1e68ddee50. The bounded evidence archive contains the exact plan/source, equation tests, complete receipt and saved four-hour solutions, plus the preceding divergence diagnostic; full forcing provenance remains in the E1 experiment.

## Record history

- 2026-12-04 · Fixed a separate four-hour development plan after E1 outcomes exposed a local continuity regression. Executed once without settings changes; all four gradient checks failed. Recorded the rejection and complete evidence without proceeding to a full replay or promotion.
- 2026-12-04 · Presentation correction: explicitly labeled the physical verdict Rejected and clarified Do not promote E2 so references to retaining stable production cannot imply acceptance of the candidate. No numerical result, scientific decision or historical evidence changed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-transport-feasibility-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-transport-feasibility-20261204.json)
