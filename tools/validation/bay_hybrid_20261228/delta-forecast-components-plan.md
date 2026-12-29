# Can a forecast keep the tidal signal while trusting the last measured salinity?

Registered before evaluation on December 28, 2026 UTC.

A point reading represents both a tidal phase and the background water mass. Can past measured changes tell us how much to keep of each predicted change?

For reporting at input sites only, separate each modeled change from the archived issue hold into mean and residual of consecutive 25-hour forecast blocks. Try the mean change only, the residual only and the entire change. Separately estimate one shared fraction on each component from all earlier, completely elapsed starts, or a single fraction on both. Estimate least squares against observed changes with equal station-start weight normalized by predicted energy and coefficients clipped to zero through one. Use no target masks in forming forecast blocks. Leave the first date unchanged on learned runs. Leave withheld sites and missing anchors unchanged.

Compare all seven intervals and five and fourteen day QUAL. Treat these as point predictions only. Reject any site loss over 5%, lost hold or QUAL wins, higher matched mean or higher mean or median paired relative error over whole or week two. Require more than 96 wins over holding and positive improvement beyond the first date. Never change the mass field. No use outside the lab.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
