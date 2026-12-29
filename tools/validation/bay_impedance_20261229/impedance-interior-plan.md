# Can an internal velocity correction reduce the last excess shear without touching any edge?

Can operators over a triangle’s interior spread the remaining sixth-degree velocity gradients while keeping every agreed boundary and transfer location?

## Design

After eliminating the discontinuities, the endpoint-smoothed sixth-degree trial still reached 2.29 times the old maximum slope on the 24-hour sample. Keep its exact boundary values and all prior edge checks. Give each affected triangle a local vector field made of its three barycentric coordinates multiplied together and multiplied by any scalar polynomial through degree two, separately in each component. This shape vanishes on every edge and its gradient vanishes at the three vertices. A vertex already above the limit is therefore a precise impossibility for this method.

Measure the peak ratio at all vertices and on a separate triangular lattice of 40 subdivisions. Keep every original point, including the nonuniform edge quadrature. Compare the least-squared gradient correction with a minimax alternative that visits the worst violation, takes a minimum-norm projection step on that supporting half-plane, and repeats. Use the target of 1.90 times the earlier patch maximum to leave a margin, step factor 1.10 and at most 200 corrections per time and triangle. No smoothing across incompatible interfaces. Do not alter a different triangle because one failed.

Require the original gradient, launch, continuity and volume checks again with unchanged tests. Keep the prescribed native release and dynamic offset. Check all three derivatives against directional differences. Use a second independent lattice of 80 subdivisions for surviving alternatives and include every changed time in the later candidate transfer if feasible. Record any blocked portion explicitly.

## Evidence and decision

Reject any movement of the corrected edge, failure of the original velocity or sign tests, or within-patch peak-gradient factor over two on any checked control. A necessary vertex or boundary test can end an infeasible alternative early. Preserve the mathematical reason separately from numerical failure or iteration limits.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

A smooth field chosen by a minimax rule is a numerical representation. It cannot establish the actual shear at a physical opening. Dense lattice checks bound the samples, not the exact supremum.
