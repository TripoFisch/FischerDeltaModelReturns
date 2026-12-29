# Do layers need their own horizontal velocities when the tide turns around an obstacle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-shear-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Layer-specific advection captured substantially more opposing motion around the slow island. Turns in the positive direction got worse.

## Question

Transport by a common speed cannot account for one half of the water entering a wake while the other leaves it.

## Method

Repeat the fixed-column and common-advection cases with layer-resolved transport. Include a linearized alternative in which the simulated vertical velocity differences act on the measured horizontal gradients but the anomaly is transported by the mean. Use no target shear as input. Require a bounded donor step, and test frame rotation, constant flow and exact mean projection. Compare signed errors and the most poorly measured region separately.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment.

## Results

With 5,363 opposing readings near the cylinder, the resolved law found 4,129 and the linear law found 4,278. The common-speed law found 3,614. False alarms rose from 2,606 to 2,983 and 2,952 respectively.

Near-island error fell from 0.684 to 0.663 and 0.655 mm/s. Penalties for turns toward positive flow rose from 0.665 to 0.797 and 0.863 seconds. Both also worsened this direction farther out.

Each mode reproduced a uniform spatial field and exchanged axes within 1e−12 m/s. The largest component among Run24 model velocities remained below 0.011 m/s.

## Physics

Momentum arriving with one layer can change the split even when both layers preserve the imposed average. The linearized gradient term is an additional source outside the bounded donor step.

## Prediction

The apparent error gain failed the timing and false alarm checks against common advection.

## Decision

Retain the failures for the faster-run test.

## Limitations

A bounded upwind step alone gives no stability guarantee for the forced solution.

Use the previously opened UWA laboratory run 24 by Paul M. Branson, DOI 10.26182/wzfp-n564, processing G0_dt2.0_de0.5_ne5. Keep only complete columns of both horizontal components outside the circular cylinder. Use instantaneous measured column means as diagnostic drivers. Never drive the vertical split with the measured shear. Quarantine the first 171 of 343 frames for initialization. The remaining 172 frames are development data. The tests contain no measured salt or external model comparison and are not genuine field forecasts. Do not open Run09.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-shear-20261229.json)
