# Can a vertical return flow stop the unstable layer response around the faster island wake?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-continuity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The first vertical-motion correction created shear in a spatially uniform flow. It failed before use on the laboratory measurements.

## Question

Layer-specific horizontal advection developed unrealistic speeds in the faster run despite a bounded donor fraction. Does omitted vertical motion explain it?

## Method

Start with the same fixed constraints. Subtract the column-average horizontal divergence on each layer to obtain a zero-depth-sum anomaly. Integrate its negative divergence upward from an impermeable bottom. Use the resulting normal velocity for donor transport between adjacent levels. Verify that the top normal velocity vanishes and account separately for the remaining column-mean divergence. Compare this continuity repair to removing advection of the measured mean gradient while transporting the anomalies with the simulated layer velocity. Try both repairs together. Report any instability as failure, including if a run must stop.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Check the rate balance by column and reject speeds that grow beyond ten times the reference forcing, regardless of point scores. Compare four and eight substeps where stable.

## Results

The constant-field test exceeded its 1e−12 m/s tolerance on 3,074 of 3,132 components. The largest difference from the isolated column was 2.554 mm/s.

The failure was reproduced with only the original divergence stencil restored in a temporary test library.

## Physics

Setting flow to zero at every unobserved face forces vertical motion beside a field-of-view edge, even when the neighboring velocities agree.

## Prediction

No flume result from the failed stencil was accepted.

## Decision

Reject the wall assumption at an observation edge. Repeat the invariant test with a velocity-difference stencil.

## Limitations

This check tests an incomplete camera mask with prescribed through-flow. A real impermeable wall requires its own boundary condition.

Use the previously opened UWA laboratory runs 24 and 21 by Paul M. Branson, DOI 10.26182/wzfp-n564, processing G0_dt2.0_de0.5_ne5 and G0_dt1.0_de0.10_ne5 respectively. Keep only complete columns of both horizontal components outside the circular cylinder. Use instantaneous measured column means as diagnostic drivers. Never drive the vertical split with the measured shear. Quarantine the first 171 of 343 frames for initialization. For Run21 start at 42 seconds and verify from 344 seconds. All verification frames are development data. The tests contain no measured salt or external model comparison and are not genuine field forecasts. Do not open Run09.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-continuity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-continuity-20261229.json)
