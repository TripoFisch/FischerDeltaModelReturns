# Does tighter hydraulic convergence fix the small water imbalance at Mallard?

Registered on December 28, 2026 UTC before inspecting the new calculations.

Can the unexplained water in the two marsh branches account for their large errors in salt?

At every 300-second step after each November start, compare stored water change to the weighted flows at both ends in channels 489 and 490. Compare all 553 channels too. Identify the worst step, the first 25 hours, every complete 25-hour window and the partial end. Compare the current tolerance of 0.0001 m to the native solver default of 0.000001 m in the same expanded driver. Repeat the tracer forecast at both sensors and eight guard gauges on the same dates. Reuse the original control runs. Report time cost and unchanged source hashes.

Count failure above one part per million of summed inflow, outflow or maximum endpoint inventory, whichever is greatest, for a block. Require all flagged marsh blocks to clear, fewer network flags, no new marsh flags and a closed tracer budget. Claim a material contribution to the errors only with at least 5 percent lower pooled RMS at each marsh station with no event loss and no guard regression above 5 percent. Sensitivity only. A change in default precision also requires independent verification and performance testing.

Exploratory sensitivity study after flagging residuals in the controls. Retain solver inputs and schedule. No production change. Use the two matching November archives and the reserve-only initialization from the marsh study in this directory. Keep all external inputs, measurement times, geometry, solver weights and tracer rules the same. Only change the Newton stopping tolerance for the hydraulic run. Historical replays with incomplete operational timing, no paired competitor. Log failures. Use signed volume differences with double precision arithmetic and no compensating source.
