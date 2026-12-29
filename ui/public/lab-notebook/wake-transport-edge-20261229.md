# Can a local velocity-gradient estimate keep the vertical return from treating every image edge as a wall?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-edge-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Vertical motion stopped the extreme speeds in the fast island experiment. Error near the island still rose, and the strongest gain depended on image quality.

## Question

Using a zero normal flux on every unobserved edge in the divergence estimate failed the spatially uniform-flow check. The imposed field cannot be uniform and also stop at an image boundary.

## Method

For the vertical return alone, estimate the divergence from differences of neighboring horizontal velocities. At incomplete stencils add no gradient from the missing side. Keep horizontal momentum exchange confined to paired observed columns. Repeat the original constant and axis checks before either flume test. Retain the original failure and compare the same three repaired modes with the previous controls. Use a separate speed stop for this follow-up.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Check the rate balance by column and reject speeds that grow beyond ten times the reference forcing, regardless of point scores. Compare four and eight substeps where stable.

## Results

With the revised gradients, all methods passed the constant and axis checks. The fastest component fell from 0.521 to 0.091 m/s in Run21. The top residual was below 6e−14 layer volumes per second. Mean horizontal divergence remained a separate external term.

The vertical return improved Run24 near error from the fixed column’s 0.713 to 0.647 mm/s. For Run21 the error rose from 3.626 to 3.730. The return detected 3,942 rather than 2,915 opposing readings, but raised 16,517 rather than 12,580 false alarms. Among high-weight cells alone error fell from 3.377 to 3.290 and false calls from 5,598 to 4,690.

Carrying fluctuations without the imposed mean gradient cut Run21 near error to 3.488 mm/s with 2,352 hits. Combining both changes gave 3.531 with only 1,886 hits. Refinement changed the return by 0.691 mm/s RMS and up to 18.36 mm/s locally, versus 0.014 RMS for the fluctuation method.

## Physics

Allowing vertical exchange suppresses runaway velocities here. The remaining sensitivity to the step size and physical visibility of the island edge warrants separate checks.

## Prediction

All three repairs missed at least one detection, timing or false-call requirement. The favorable image subset cannot rescue the full sample.

## Decision

Keep the return calculation as a diagnostic and reject these settings for use in an estuary.

## Limitations

Image weight does not measure absolute velocity uncertainty. Excluding low-weight columns from scoring changes the evaluated geometry and leaves the driving fields unchanged.

Use the previously opened UWA laboratory runs 24 and 21 by Paul M. Branson, DOI 10.26182/wzfp-n564, processing G0_dt2.0_de0.5_ne5 and G0_dt1.0_de0.10_ne5 respectively. Keep only complete columns of both horizontal components outside the circular cylinder. Use instantaneous measured column means as diagnostic drivers. Never drive the vertical split with the measured shear. Quarantine the first 171 of 343 frames for initialization. For Run21 start at 42 seconds and verify from 344 seconds. All verification frames are development data. The tests contain no measured salt or external model comparison and are not genuine field forecasts. Do not open Run09.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-edge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-edge-20261229.json)
