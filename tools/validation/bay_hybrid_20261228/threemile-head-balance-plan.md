# Does the solver preserve a steady energy profile through changes in area?

Registered before evaluation on December 28, 2026 UTC.

The hydraulic equations average wetted area at multiple sections. Can that average leave a force at a constant total head?

Derive a gradient based on mean velocity times discharge difference plus averaged storage area times the change in kinetic head. Compare original momentum flux on synthetic converging and widening sections at equal discharge and equal total head. Check soundness with reversed orientation, constant area and finite differences of both endpoint Jacobians. Include both slow and fast solver implementations.

Require zero steady residual in the inviscid idealized case to roundoff, agreement on constant section, and relative Jacobian error below 1e-6 on smooth wet samples. Keep as a separate smooth-flow approximation because it trades flux conservation for better variable-section balance.

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.
