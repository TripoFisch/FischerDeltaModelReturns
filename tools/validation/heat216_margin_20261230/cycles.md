# Can the bank forecast add a daily swing without changing average heat?

Registered 2026-12-30T15:21:21.170977+00:00.

Would retaining intraday shoreline heating but removing its average contribution preserve the first-day gain on more dates?

Measured differences between a shallow edge and deeper channel may repeat daily even when their mean temperatures reflect the same throughflow. A zero-mean time filter tests that hypothesis at thermometers, without supplying or removing heat from the model.

A follow-up to the margin experiment. Keep its inputs, earlier point estimate, geometry, mass and heat checks and tide-prism fraction. Compare the passive benchmark and both failed active estimates directly.

Primary. For each 24-hour forecast block from issue, subtract the mean difference between the half-cycle active bank prediction and the original pair estimate. Return only this centred anomaly to pair. Keep the incomplete final block by centring over its available forecast points. Verify zero total correction in each block to 1e-10 degrees. Use the archived full atmospheric forecast available at issue, never the observed temperature or weather after issue.

Alternatives. Start from the passive forecast instead of pair and use the centred active-minus-passive term. In the second alternate, centre the entire three-residence spectrum around the passive signal. Include an arm with a continuously sliding 24-hour mean around each point using available forecast values at the edges. This last sensitivity avoids block jumps but has no zero-sum guarantee.

Use the shared thresholds and inspect start or site harms, first hour, first day and week two. Track the largest change in the period-to-period correction at each midnight relative to issue. A block step larger than the previous whole-day maximum absolute change in the preceding corrections on a date disqualifies that formulation for automatic use. This is research only. Do not revise the primary from these comparisons.

See [shared controls and decision criteria](design.md).
