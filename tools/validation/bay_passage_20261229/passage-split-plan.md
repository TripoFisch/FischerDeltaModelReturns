# Can the existing tracer represent an aperture profile by refining only the mouth edge?

Can two edge points reduce reversed flow in the original piecewise-linear tracer while retaining section flux and the three old triangle vertices?

## Design

Use the first 25 hourly samples only. Split each newly opened face at 2% and 98% of its width. Retain every original vertex, edge point, water depth and the opposite triangle vertex. Within the two small endpoint sections let the velocity transition linearly to a central profile. Preserve original tangential velocity. Compare uniform central velocity with a two-component slope chosen to match the exact depth-times-velocity integral and the summed product of means over all three sections. If no nonsingular solution exists use the uniform trace only and mark the second option unsupported.

Repeat with 1% and 5% endpoint fractions. Check the direction over the complete edge and at the launch one metre into the triangle using the actual barycentric location. Track the opposing linear-profile fraction, change to integrated flux, minimum triangle angles and the smallest subedge dimension. Require all three child midpoints to retain the existing contact. A solver that rebuilds its own crossing classifications would still require separate study.

## Evidence and decision

Use the prior signed current, midpoint and integral tolerance. Require at most 5% opposing length, no wrong launch sign and no increase over 10% in peak speed. Keep child triangle skew and substep risks explicit. A route passing only in an infinitely narrow endpoint layer fails this check.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

The proposal redistributes a prescribed velocity over an existing face. It does not change the hydraulic cross section and it cannot recover a measured velocity profile.
