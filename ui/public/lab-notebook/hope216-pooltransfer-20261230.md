# Can an isolated pool stop at equilibrium without changing ordinary steps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-pooltransfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The proposed switch completed 124 moving arrivals correctly and left earlier calculations untouched. Those earlier steps were still approximate. Switching abruptly to the exact result caused a large jump in the amount transferred. Reject the switch.

## Question

Does the continuous settling condition transfer to independent hydraulic controls with different openings? Can a local event finish the remaining water transfer conservatively, without treating the zero end flow as the interval mean?

## Method

Use only the independent synthetic reservoir geometries already defined in Rust and Python hydraulic tests. Reuse the one-square-kilometre area, the 50-square-metre symmetric orifice, the asymmetric two-device weir of five metres per device, and the independent 50-metre breach with a fixed level at its mean. Transfer the shapes rather than the time-dependent original tests. No external measurements, real site dates or verification periods. Use native-law checks for submerged devices. Both flow directions, exact rest and unrelated timing controls are required.

Derive independent closed-form trajectories for constant area and both signs. Compare the static event candidate with the original theta = 0.6 discrete balance, an overshoot-triggered split, a simple clipped endpoint and the fully implicit control. The candidate must preserve the unmodified balance if no equilibrium is reached, carry signed integrated volume to equilibrium only once if it is reached, and store the final zero flow separately. Give failures and benefits equal treatment. Compare at initial absolute heads 0, 1e-12, 1e-5 and 0.02 metres. For each nonzero head test durations 0.125, 0.5, 0.999, 1.0, 1.001, 1.2, 1.5 and 3 times the analytical arrival time. Include fixed 75, 150 and 300 second intervals. Ties at exact arrival may be examined at floating-point precision. No adjustment to these criteria after inspecting results.

Test the preconditions explicitly. Exclude nonconstant or unequal exterior levels, unknown stage support, flow links to a dynamically changing network, moving gates, inactive support, crossing device thresholds, external forcing, or a mismatch between an incoming state and its direction of flow. Preserve the unsupported case rather than forcing exchange. Validate adjacent intervals and repeated steps for an equilibrium that persists. No adapter changes, compilation or installed solver modifications.

Require agreement between independently computed arrival times within 1e-7 seconds or 1e-9 relative, conservative accepted exchange within 1e-6 cubic metres, an identical unaffected discrete step, and no unsupported updates. Record failed alternatives and identify any missing network or channel evidence before proposing further work.

## Measured

Supported and refused cases, end head, end flow, integrated signed exchange, reversal, water residual, accuracy versus analytical controls, timing agreement and ordinary-step preservation. Distinguish overlapping synthetic cases from independent measured outcomes.

## Results

Across 207 constructed steps the arrival test recognized all 124 moving cases that reached equilibrium. It retained all 74 earlier steps exactly and preserved zero transfer at rest in nine cases. The largest water imbalance was below 4 × 10⁻¹² m³. All 19 unsupported inputs were refused.

A sign reversal alone identified 70 of the 124 moving arrivals. Clipping the end state and still using weighted endpoint flows broke the volume check in 64 of those 70 cases. Recording the integrated transfer separately allowed subsequent resting steps to move zero water.

The largest retained error before arrival was 632 m³. In an orifice control starting 2 cm below the exterior level, extending the interval from 99.9 percent to 100 percent of the time to equilibrium changed the physical volume transfer by 0.02 m³. The proposed switch changed it by 443.93 m³. This failure outweighs the correct endpoint and water budget.

## Physics

Reaching the correct final level and conserving water are necessary. The model also needs a continuous approach to that level. An abrupt change in the numerical integration rule creates a misleading sensitivity to the length of a time step.

## Prediction

No forecast score or comparison to another model.

## Decision

Reject an abrupt switch at equilibrium. Keep the physical arrival check and separate integrated flux as diagnostics, and test continuous trajectories on both sides. No solver changes.

## Limitations

A single prescribed exterior level over a complete time interval and fixed hydraulic connections are strong assumptions. A measured plateau does not by itself validate them. The test has no field score or deployment implications.

The three geometries are independent synthetic controls from repository tests with the outside level held fixed. The test requires consistent incoming flux and does not establish support in a connected production network.

## Reproduction

See the method guide for the two earlier study folders required on PYTHONPATH. Run python -B tools/validation/hope216_pooltransfer_20261230/verify216.py from the repository root.

## Record history

- 2026-12-30 · Registered 2026-12-30T19:24:41.602774+00:00 before evaluating new results.
- 2026-12-30 · Completed 2026-12-30T19:27:22.144245+00:00 after reproducing the source cases and verifying the registered comparisons. No adjustment to the model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-pooltransfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-pooltransfer-20261230.json)
