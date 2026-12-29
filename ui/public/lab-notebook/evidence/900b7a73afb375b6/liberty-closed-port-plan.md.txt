# Can an inactive branch leave the original hydraulics unchanged?

Registered before evaluation on December 28, 2026 UTC.

The coincident split failed its identity test. Is the extra unknown sufficient to cause this, or do two independently solved wet orifices behave differently?

Keep the southern coefficient and initial flow exactly intact. Add explicit closed eastern and northern ports with zero flow at 318 and 319. Preserve all original opening columns and compare full warmup and replay volumes and flows and replay salinity to the original, in relative L2 norm. Also test two coincident openings merged analytically before solver assembly by adding the coefficients and initial flows. Verify exact identity of all assembled data against the original. Retain the failed split receipts. Do not extrapolate the success of an absent equation to a closed-port run.

Require relative differences under 1e-5 separately on every start and identical input upon merging. If the closed control passes use this fixed two-extra-port network in the next trial. Otherwise diagnose before any adoption. No comparison can override an identity failure.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
