# How far can a gauge describe water on connected reaches?

Registered before evaluation on December 28, 2026 UTC.

The previous restart used a small subset of gauges. How many other input stations have a persistent disagreement over one tide after accounting for the existing initialization?

Audit the allowed input sites only. Work on the 25 hour model channel means and matched historical conductivity using the original coverage, plausibility and 3% or 5 µS/cm dead band. Subtract any existing channel-mean correction. Diagnose stability separately across the two halves of the tide. Use no excluded site during initialization. Build a graph only from tidal and river connections represented by the original channel incidence. Record disconnected sites and duplicate support.

A larger error or multiple observations on the same channel cannot by themselves justify a change. Check that the unchanged case reproduces the original and screen over all starts.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
