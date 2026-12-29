# Can bend resistance fix Threemile without adding artificial storage?

Registered before evaluation on December 28, 2026 UTC.

Does the model need more hydraulic resistance where the path bends or contracts?

Hold volumes, sections, section locations, clocks, existing restart and lengths fixed. Test three independent mechanisms on channels 309 and 310. First translate the map arc into friction length alone by multiplying Manning n by the square root of mapped over native length. Second transfer the existing layered bend loss law to the stage-dependent conveyance. Third transfer only its symmetric contraction law. Preserve every surveyed width and use perimeter only to encode resistance. No future gauge calibration.

Require lower median tidal amplitude error at Threemile, lower flow RMSE on most starts and lower full conductivity error on most supported dates there. A zero-effect mechanism, nonfinite geometry or failure of the numerical solver disqualifies the candidate. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
