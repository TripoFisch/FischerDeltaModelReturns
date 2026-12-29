# Does the island result survive a faster flume run if we start after two missing frames?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-restart-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The faster experiment exposed unstable advection. Even the stable common-speed variant lost near-island detections.

## Question

Run21 fails its registered regular-clock gate. Both missing frames are at the start, before any planned evaluation. Can we still test the original final half without making up observations?

## Method

Use only the continuous portion from 42 through 686 seconds, preserving the originally reserved second half starting at second 344. Throw away earlier observations entirely. Assess the same methods, geometry, depth, complete-column and image weight conditions as the failed comparison. Reinitialize after the last gap. Use four substeps per frame in both experiments for the main comparison and eight as a convergence check. Resolve the recorded velocities over the actual time step.

## Measured

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment.

## Results

Starting at second 42 left 302 initialization and 343 verification frames across 2,986 complete columns. Common advection cut near and far error from 3.626 to 3.442 and 2.283 to 2.160 mm/s. Near hits fell from 2,915 to 2,524 of 9,138. Far hits rose from 18,571 to 23,267, but false alarms rose from 12,255 to 14,422.

The nominal forcing scale was 0.02764 m/s. The resolved and linear calculations reached components of 0.521 and 63.54 m/s despite donor fractions no greater than 0.8. Far resolved error increased from 49.51 to 76.78 mm/s with twice as many substeps.

Even restricting the calculation of scores to high image weights left a loss of 389 correct near-island detections under common transport. All methods closed the sampled mean to 7e−15 m/s.

## Physics

The forced mean can be correct while the modeled split becomes physically impossible. Closing the mean does not supply a compatible vertical return velocity.

## Prediction

The earlier ranking fails in stronger flow. The very large values are failed simulations and remain visible in the tables.

## Decision

Reject both unsupported layer laws. Test a continuity correction and a method that carries only differences from the mean.

## Limitations

The faster record differs in image treatment and time step. The failure does not isolate current strength as the only cause.

Only metadata and the clock of the faster deployment were inspected before the revised test. The two missing seconds were 15 and 41. No interpolation fills them. The second deployment has different image processing, so a change in skill cannot be entirely attributed to the faster current. Run09 remains held out.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wake-transport-restart-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wake-transport-restart-20261229.json)
