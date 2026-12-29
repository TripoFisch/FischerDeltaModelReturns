# Will enforcing water continuity in every volume stabilize reversing layers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-column-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Balancing every volume recovered more opposing layers. Near the faster island it nearly doubled false alarms.

## Question

Vertical exchange stopped the runaway velocities near the island but the estimate depended on missing neighbors and integration step. Can a fully balanced three-dimensional water flux resolve that?

## Method

Add the simulated layer speed departures from the complete 24-volume mean to the projected mean face speeds. Use the matching anomaly at the exterior edges. Integrate the remaining face divergence upward to an impermeable surface. Use a conservative donor calculation for both momentum components with exterior values copied from the closest fluid. Track water continuity, net boundary transfer, bed traction and pressure acceleration independently. Use no measured shear or observed vertical velocity.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and compare transport to the earlier bulk and return methods at the same cutoff.

## Results

In the slow run near-island RMS error went from 0.678 to 0.645 mm/s versus the new common-speed control. Correctly oriented detections rose from 3,613 to 4,193. Timing penalties fell in both directions, from 1.235 and 0.667 to 0.971 and 0.653 seconds.

Fast-run near error rose from 3.448 to 4.107 mm/s. Detections rose from 2,648 to 4,744 but false calls rose from 12,323 to 24,182. The higher-weight subset also worsened, from 3.174 to 3.591 mm/s.

The surface closure residual was below 1.3e−12 layer volumes per second across all trials. Normalized boundary momentum imbalance stayed below 3e−18 m/s. Halving the step changed the fast full calculation by 1.053 mm/s RMS, up to 27.14 mm/s locally.

## Physics

A balanced three-dimensional flux suppressed the previous extreme velocities. The measured mean still requires a pressure correction and the inferred vertical motion need not match the actual wake.

## Prediction

Transport closure was successful, but velocity accuracy failed to transfer and refinement remained sensitive.

## Decision

Reject this formulation for an operational forecast. Preserve the ledger and compare simpler transport speeds.

## Limitations

Vertical exchange is inferred by continuity, not compared with measured vertical velocities. External inflow copies the nearest simulated profile.

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-column-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-column-20261229.json)
