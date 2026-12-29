# Does the island result survive a faster flume run if we start after two missing frames?

Registered December 29, 2026 UTC before evaluation.

Run21 fails its registered regular-clock gate. Both missing frames are at the start, before any planned evaluation. Can we still test the original final half without making up observations?

Use only the continuous portion from 42 through 686 seconds, preserving the originally reserved second half starting at second 344. Throw away earlier observations entirely. Assess the same methods, geometry, depth, complete-column and image weight conditions as the failed comparison. Reinitialize after the last gap. Use four substeps per frame in both experiments for the main comparison and eight as a convergence check. Resolve the recorded velocities over the actual time step.

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment.

Only metadata and the clock of the faster deployment were inspected before the revised test. The two missing seconds were 15 and 41. No interpolation fills them. The second deployment has different image processing, so a change in skill cannot be entirely attributed to the faster current. Run09 remains held out.
