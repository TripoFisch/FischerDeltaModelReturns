# Can a local circulation correction fix direction without changing any neighboring face flow?

Could one triangular streamfunction at each aperture recover the correct through-flow while leaving adjacent water exchanges intact?

## Design

Independently of the nodal correction, construct a scalar circulation on each touched triangle proportional to the product of the endpoint barycentric coordinates. Its velocity is a ninety-degree rotation of the planar gradient. The correction has a linearly changing normal component on the selected edge, with zero midpoint value. It has zero normal signature on both neighboring edges and zero velocity divergence. Choose the amplitude to cancel the original edge-normal slope. Sum contributions when two affected faces share a triangle.

Recompute the one-metre launch speed and face profile at retained and alternate contacts. Compare both endpoints of all neighboring edges before and after, and the triangle integral of divergence after multiplying by the varying linear water depth. Check the difference between flux from exact depth times velocity integration and the existing midpoint convention. Test a second implementation acting on linearly reconstructed depth transport rather than velocity. Start that implementation with constant transport per edge equal to the solver’s own midpoint product and use its rotated correction to remove boundary variations in the linear component.

Use only the three meshes and first 25 hourly inputs. Freeze any candidate before a separate temporal extension. Compare with constant-velocity and unequal-depth synthetic triangles. Keep any changed interior conveyance, nonzero depth residual, changed global forcing or inability to encode in the existing engine explicit.

## Evidence and decision

Require a correct sign both on the opening and at the launch, matched section discharge, unchanged adjacent integrated flux, no new internal normal jumps, and no growth in maximum speed above 10%. An unencodable representation remains an offline bound even when its mathematics passes.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

Water velocity and transport differ on a sloping bed. Exact local continuity of one does not imply exact continuity of the other. This intervention does not infer measured circulation.
