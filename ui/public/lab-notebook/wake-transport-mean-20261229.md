# Does the wake remember a vertical velocity difference carried in from elsewhere?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-mean-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Carrying the difference between layers through the slower wake beat keeping each column in place on all four turn comparisons.

## Question

Molecular diffusion on a fixed column recovered the split better than two-layer drag. How much does horizontal advection of that split matter?

## Method

Use the earlier 24-volume column and the measured U and V column means. Before imposing the next mean through a common pressure acceleration, advect each horizontal momentum component at the depth-averaged horizontal speed with a donor-cell step in each direction. Compare carrying the perturbation only with carrying the complete velocities. Use zero normal gradients at unsupported points, no flow through the cylinder and check halving the integration step. Count balance changes due to divergence, pressure forcing and the bed separately from the numerical residual.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment.

## Results

In Run24 the velocity error near the island fell from 0.713 to 0.684 mm/s. Correctly oriented opposing readings increased from 3,011 to 3,614 of 5,363. False alarms dropped from 3,618 to 2,606. Errors in the two turn directions including misses fell from 1.400 and 0.755 seconds to 1.263 and 0.665.

Farther away the error fell from 0.450 to 0.446 mm/s. Hits rose from 6,817 to 6,880 of 7,824 and false alarms fell from 6,958 to 6,695. The high image-weight subset also improved in both zones.

Transporting only departures from the mean and transporting the whole profile agreed to 1e−12 m/s for this comparison. Doubling the integration frequency changed the carried estimate by 0.00382 mm/s RMS.

## Physics

The pressure constraint can absorb a common horizontal increment. What changed was the vertical velocity difference arriving from the neighboring water.

## Prediction

The slower tank test passes against fixed diffusion at the primary cutoff. A separate, faster case is needed.

## Decision

Keep common-speed transport as a reference in both experiments.

## Limitations

The measured column mean enters every step. The flow past the camera boundary and through the unseen parts of the water column remains unknown.

Use the previously opened UWA laboratory run 24 by Paul M. Branson, DOI 10.26182/wzfp-n564, processing G0_dt2.0_de0.5_ne5. Keep only complete columns of both horizontal components outside the circular cylinder. Use instantaneous measured column means as diagnostic drivers. Never drive the vertical split with the measured shear. Quarantine the first 171 of 343 frames for initialization. The remaining 172 frames are development data. The tests contain no measured salt or external model comparison and are not genuine field forecasts. Do not open Run09.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-mean-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-mean-20261229.json)
