# How much evidence remains if calibration and background swings act together?

Registered before evaluation on December 28, 2026 UTC.

A signal near a calibration or tidal limit could look persistent by chance.

Apply the triangular and mean-survivor rules to the repeated half-tide discrepancies. Before applying variance weighting subtract one pre-issue residual standard deviation in magnitude, with zero as the minimum. Separately require the signed discrepancy to recur over a central half tide as well as the first and last halves, with the same two spatial rules and original variance weighting. Do not select by station.

Use the joint rules in delta-ec-parcel-average. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
