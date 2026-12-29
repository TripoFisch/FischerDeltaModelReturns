# Can a local circulation correction fix direction without changing any neighboring face flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-stream-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Rotating a local velocity gradient repaired all tested signs but changed the depth-weighted water budget by up to 25 m³/s.

## Question

Could one triangular streamfunction at each aperture recover the correct through-flow while leaving adjacent water exchanges intact?

## Method

Independently of the nodal correction, construct a scalar circulation on each touched triangle proportional to the product of the endpoint barycentric coordinates. Its velocity is a ninety-degree rotation of the planar gradient. The correction has a linearly changing normal component on the selected edge, with zero midpoint value. It has zero normal signature on both neighboring edges and zero velocity divergence. Choose the amplitude to cancel the original edge-normal slope. Sum contributions when two affected faces share a triangle.

Recompute the one-metre launch speed and face profile at retained and alternate contacts. Compare both endpoints of all neighboring edges before and after, and the triangle integral of divergence after multiplying by the varying linear water depth. Check the difference between flux from exact depth times velocity integration and the existing midpoint convention. Test a second implementation acting on linearly reconstructed depth transport rather than velocity. Start that implementation with constant transport per edge equal to the solver’s own midpoint product and use its rotated correction to remove boundary variations in the linear component.

Use only the three meshes and first 25 hourly inputs. Freeze any candidate before a separate temporal extension. Compare with constant-velocity and unequal-depth synthetic triangles. Keep any changed interior conveyance, nonzero depth residual, changed global forcing or inability to encode in the existing engine explicit.

## Measured

Require a correct sign both on the opening and at the launch, matched section discharge, unchanged adjacent integrated flux, no new internal normal jumps, and no growth in maximum speed above 10%. An unencodable representation remains an offline bound even when its mathematics passes.

## Results

For each grid the velocity circulation passed 150 launch and midpoint direction checks. The adjacent edge flux changed by less than one millionth of a cubic metre per second.

The velocity field had essentially zero added divergence. Its product with a sloping water depth still changed the volume crossing an opening by up to 25.004 m³/s.

The affine transport version preserved its own midpoint budget when applied everywhere. Restricting it to one triangle next to the pre-existing field introduced a normal transport jump up to 1.43 m²/s.

## Physics

A circulation that preserves area can move water between deeper and shallower parts of a face. A local repair needs the whole depth-weighted edge trace.

## Prediction

No field estimate of the velocity profile or independent parcel path was available.

## Decision

Do not insert either representation as a local correction. Carry the zero-neighbor property into a depth-aware version and test a separate mesh refinement.

## Limitations

Water velocity and transport differ on a sloping bed. Exact local continuity of one does not imply exact continuity of the other. This intervention does not infer measured circulation.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not insert either representation as a local correction. Carry the zero-neighbor property into a depth-aware version and test a separate mesh refinement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-stream-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-stream-20261229.json)
