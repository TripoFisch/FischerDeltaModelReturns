# Do layers need their own horizontal velocities when the tide turns around an obstacle?

Registered December 29, 2026 UTC before evaluation.

Transport by a common speed cannot account for one half of the water entering a wake while the other leaves it.

Repeat the fixed-column and common-advection cases with layer-resolved transport. Include a linearized alternative in which the simulated vertical velocity differences act on the measured horizontal gradients but the anomaly is transported by the mean. Use no target shear as input. Require a bounded donor step, and test frame rotation, constant flow and exact mean projection. Compare signed errors and the most poorly measured region separately.

Compare the common measured column mean with no vertical difference, the previous drag and the same confined diffusion column at the same clock. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment.

Use the previously opened UWA laboratory run 24 by Paul M. Branson, DOI 10.26182/wzfp-n564, processing G0_dt2.0_de0.5_ne5. Keep only complete columns of both horizontal components outside the circular cylinder. Use instantaneous measured column means as diagnostic drivers. Never drive the vertical split with the measured shear. Quarantine the first 171 of 343 frames for initialization. The remaining 172 frames are development data. The tests contain no measured salt or external model comparison and are not genuine field forecasts. Do not open Run09.
