# Can a common water balance reconcile point speeds and tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/green-dye-continuity-20261229.html) · Duwamish measured reversals · 2026-12-29 · completed

Jointly reconstructing volume and discharge removed the false early August signal at East Marginal but did worse at omitted current meters.

## Question

Does enforcing volume balance remove the false first-tide arrival at East Marginal and recover three distinct passages at Cherry?

## Method

Use a constrained projection to combine uncertain current measurements, section volumes and Renton inflow. Compare an imposed stage budget, a variable upper boundary and a joint reconstruction allowing bounded section area corrections. Retain measured velocities at their own support, report the size of corrections and audit hold-one-meter-out checks. Keep unconstrained and failed candidates.

## Measured

Require nonnegative storage and exact numerical continuity through the last surveyed section. For a useful transfer, require better sign and magnitude at left-out meters as well as improved dye timing, pulse shape and arrival count on both study dates.

## Results

Using five surveyed sections and adjusting point velocity for depth, a water-balance projection reduced mean dye curve error from 128 to 47 minutes in August and from 38 to 26 in September.

Against omitted velocity measurements, error rose from 0.080 to 0.128 m/s in August and from 0.113 to 0.178 in September. Including the weakest September dye station reversed the curve advantage.

## Physics

A changing volume can shift arrival times substantially. The projected volume corrections reached 22% and 30%.

## Prediction

Both tracer sequences were recovered at Cherry. The withheld meter and missing weak signal block a transfer claim.

## Decision

Keep conservation as a constraint. Reject the unrestricted joint projection for operational estimates.

## Limitations

Historical 1965 tracer experiments in the lower Green–Duwamish. Compare reconstructed methods under specified input support only. Do not relabel late observations as issued forecasts or count the same river releases in two publications as separate observations. Preserve prior studies. No operational change.

Two measured river releases with shared stations. Velocities and levels include endpoint assumptions. The shapes are normalized reconstructions from plotted point measurements. Test conditions can differ substantially from a section-wide signal.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_dye.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/green-dye-continuity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/green-dye-continuity-20261229.json)
