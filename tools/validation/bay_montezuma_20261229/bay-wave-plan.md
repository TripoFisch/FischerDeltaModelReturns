# Which Bay floodplain grids would notice an explicit wave-step change?

Registered 29 December 2026 UTC after the [isolated-cell result](wave-remote-plan.md).
Treat this as a transfer and cost check only. Keep the [original seven-day spin](gate-replay-plan.md),
historical conditional boundary handling, region packages and verified
2.1.3 control. No operational or configuration edit. No new gauge series,
held-out records, protected dates or calibration. Only use previously studied
development cases. Candidate code is isolated to the stated waveform patch.

## Scope and sources

Trace solver selection from the runner through the bindings and the operator.
Record the option actually passed and real grid names on the original
development controls. Do not claim impact on a semi-implicit default or on
a lumped storage pool. Preserve the original and candidate code checksums
and a minimal reproduction. Compare the three water-bearing candidates
where available as follows.

* For August 19 and November 2 (08 UTC) record unchanged native 5-minute
  water levels at each relevant floodplain node from the original archived
  forcing and operating schedule. Include October 3 if available. Check
  that the ordinary run exactly reproduces the prior controls. Read no
  observations into the new test. Preserve all increments.
* Use the original package geometry for every deployed floodplain grid
  attached by the runner, including New Hope and ground west of Snodgrass
  Slough if supplied. Separately test the McCormack-Williamson block when
  available, labeling that it is normally represented as a pool when the
  configuration calls for one. Use the original static builder with its
  date-sensitive work history and do not count anything twice.
* Add the 797-cell 45 m Bradmoor research grid in a stand-alone test.
  Use its upstream and downstream node levels from the same control, five
  independently checked opening faces and emergent roughness assumption.
  Repeat the active condition at uniform roughness and with the alternate
  lower sill. Do not count any of those as production defaults.

## Numerical comparison

Use the original and equal-step explicit block solver with imposed linearly
interpolated external levels, no wind, the original weir and roughness
treatment, and at-rest initialization through the actual banks from the
minimum starting node level. This is an isolated block check with realistic
forcing. It cannot stand in for feedback in the coupled network.
Start at the same warm-up epoch. Use at least 48 consecutive hours, retaining
five-minute samples for comparison after the first 12 hours. Include both
rising and falling tides. If dry throughout, report this explicitly and
forgo expensive refinements where nothing moves. Extend active cases to
include the issue and its first 48 hours if practical. Do not alter the
observed surroundings in order to flood a dry control.

Compare host intervals of 300, 150, 75 and 37.5 seconds and continue to
18.75 seconds on the primary active grid where feasible. Keep pressure
samples identical at common instants. Use both kernels in the original
semi-implicit mode at 300 seconds to verify identity. Include repeated
paired runs, with reversed order for the 300 and 75 second cases. Measure
CPU and elapsed time separately. Count internal steps. Stop an unsafe
or nonfinite run. Reject a numerically invalid state if volume drift
exceeds one part per million of gross traffic or initial water, if any
water is negative beyond solver precision, or if initial inputs change.
Compare whole-domain volume, wet extent, local depths, reversal, discharge
at physical cuts and accepted time-step count across rates. Identify
dry or unsupported cells and retain failures as well as differences.
Use the finest pair at the same explicit settings to estimate time
dependence. Treat improvement as material only if the discrepancy with
the refined profiles is reduced under both reference choices without
a cost premium over 25%, with no additional failures or adverse peak
movement. If the current code is semi-implicit, the appropriate result
is no operational exposure regardless of the explicit sensitivity.
No production or accuracy claim.
