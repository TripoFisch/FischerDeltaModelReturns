# Can unsteady resistance vanish in steady flow?

Registered before evaluation on December 28, 2026 UTC.

A sea-tide correction improved local currents but retained a mean circulation. Can we retain the mapped loss only during acceleration and deceleration?

Compute signed friction head from full velocities. Subtract a causal exponential low pass of the signed velocity product using the M2 inverse angular frequency as its response time. Test zero lag-response memory in the projected circulation, then carry circulation inertia, then include extra mapped acceleration. Initialize with the prior tidal day and use earlier values alone for the filter. Keep the unaltered water supply and the original storage geometry.

Repeat threemile-steady-head, including four improved signed volumes, lower discharge RMSE and lower QUAL mean with no lost wins, direction, closure and all-site screens. Check exact zero forcing for a constant velocity. No adoption without an online, coupled test. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
