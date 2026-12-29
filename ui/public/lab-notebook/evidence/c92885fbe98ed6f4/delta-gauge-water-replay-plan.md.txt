# Can the surviving-water gauge estimate run without the Delta archive?

Registered before evaluation on December 28, 2026 UTC.

A portable model needs the estimate to depend on measured history and modeled water, not station IDs or development files.

Implement the passing surviving-water rule as an opt-in point helper using 25 pre-issue hours, increasing model times, upstream flows, volumes, original forecasts and caller-supplied quality control. Keep physical salt untouched. Require receipt times by default. Recreate every eligible and unsupported gauge in the six reference runs with explicit replay mode. Test irregular clocks, insufficient coverage, revisions, reverse flow, changing volume, and the response of water that exited before the tide turned.

Keep only if observed inputs and results match the registered traceoldoutside calculation within 1e-8 µS/cm, no excluded forecast changes occur and synthetic budget, timing, positivity and regression tests pass. No fit to an individual station and no change to issued products.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
