# Does moving the velocity difference on a balanced water flux improve island turns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-flux-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Balancing the horizontal water flux helped the slower wake, but in the faster run it raised false calls close to the island.

## Question

The common-speed correction helped velocity error in two island flows but lost detections and timing. Is some of this due to imperfect water balance in the driver?

## Method

Form depth-mean face velocities from adjacent sampled means. Treat missing interior columns as solid and exterior camera edges as open with zero normal gradient in the transported field. Find the least Euclidean change to the face flows that removes divergence in each wet column, including flow across the camera edge. Use those flows for all layers. Preserve the original sampled mean with a pressure acceleration. Compare the original fixed, bulk and vertical-return tests, verify through-boundary balance, pressure impulse, invariance on a uniform field and axis swap.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and compare transport to the earlier bulk and return methods at the same cutoff.

## Results

The wet grid retained 2,977 columns in Run24 and 2,986 in Run21. The least-change correction to face speed was 0.153 and 1.562 mm/s RMS respectively. Maximum residual divergence was below 5.4e−14 per second.

Near the island in Run24, error fell from 0.684 to 0.678 mm/s versus previous common transport. False calls fell from 2,606 to 2,473. Correct detections fell by one of 5,363 opportunities. The positive turn penalty rose from 0.665 to 0.667 seconds.

In faster Run21 near error went from 3.442 to 3.448 mm/s and false alarms rose from 9,657 to 12,323. Farther out, error fell from 2.160 to 2.138 and signed detections rose from 23,267 to 23,674.

## Physics

A divergence-free driving flux is possible with very small adjustment in the slow run. In the fast run, balancing required a larger change relative to the measured face velocities.

## Prediction

The water ledger closed in both experiments. Correcting the flux alone did not resolve the timing and detection problems.

## Decision

Keep this as a balanced control. Do not use a successful continuity check alone to select the transport law.

## Limitations

The measured elevations omit part of the depth and velocity components near the bed. Interior gaps may be caused by image loss instead of an actual solid boundary.

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-flux-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-flux-20261229.json)
