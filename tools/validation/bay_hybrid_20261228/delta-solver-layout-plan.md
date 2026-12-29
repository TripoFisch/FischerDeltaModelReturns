# Why do identical equations give different tides?

Registered before evaluation on December 28, 2026 UTC.

Can ordering effects on Newton convergence explain the apparent change when two permanently shut ports are added?

Run a paired unmodified and shut-port comparison on each date at 1e-6 relative Newton tolerance, two orders tighter than the current setting. Log solver interval splits and compare gate settings and water. Trace the largest EC change back to the first changed steps and compare both to prior unmodified water. Keep the 1e-4 results. If tighter convergence fails, distinguish equation layout from changed stopping criteria by explicitly removing zero-flow ports and merging like apertures before assembly.

Require relative L2 at most 1e-5 for flow, volume and station EC in every paired comparison. Whole-series checks must still pass before considering a solver change. Any new opening results at tighter tolerance remain diagnostic and require validation against the same tolerance. Preserve all original identity failures.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
