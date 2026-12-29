# What changes if faster water carries more evidence?

Registered before evaluation on December 28, 2026 UTC.

A slow reversal contributes as many labeled release times as a main tidal stream. Does a water-volume distribution better approximate what a section receives?

Start with the already evaluated full-tide signal and surviving directional triangles, without a variance adjustment. Weight each possible release by its absolute local discharge interpolated between ends, by exp of minus cumulative exchanged volume divided by contemporaneous storage after release, and by their product. Separately integrate each unweighted triangle over a receiving cell rather than sampling its midpoint. Apply across all eligible reaches. No station correction.

Use delta-salt-uncertain-footprint jointly with delta-dispersed-arrivals. Require more than 96 holding wins, no mean or win loss on either QUAL horizon and all seven regional and held-out checks. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
