# Can turning along the river mouth ease the strain in its surrounding water?

Do launch and continuity survive if velocities are allowed to turn parallel to the opening, preserving the full target normal speed?

## Design

At the same 12 endpoints keep the assigned normal component but add a free speed parallel to each mouth. Where more than one normal is assigned, freeze the endpoint. Recompute the same rounded sixth-degree edge shape at every touched triangle, which must preserve the old midpoint and integrated transport on every adjacent edge and the exact prescribed mouth normal. Independently check those properties.

Over the common time-specific triangular patch, repeatedly project the worst ratio above 1.90 onto its local linear supporting plane. Use both the original points and a 40-division triangular grid. Permit up to 200 projections per time and return the best iterate including zero. Cap each tangential change at the magnitude of that endpoint's original shift. Try a separate unrestricted projection if bounded movement is insufficient. Recheck survivors on an 80-division grid, all native launch points, the dynamic offset and the old closure and speed checks.

As a distinct alternative, jointly vary the same bounded tangent speeds and the interior-only bubbles from the previous study, minimizing the same peak and retaining the best iterate. All coefficients must be solved using the current time alone. Reserve the mixed forcing on three geometries as transfer for any complete solution.

## Evidence and decision

Use the unchanged gradient ratio ≤2 and 1.10 maximum speed test. Require the previous launch, closure and transport tests too. Reject any failure. A stopped projection without a feasible solution is inconclusive about other shapes.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

Changing the velocity parallel to an opening may affect later trajectories. This is a numerical test with no observed local velocity field and no bank-friction or turbulence closure.
