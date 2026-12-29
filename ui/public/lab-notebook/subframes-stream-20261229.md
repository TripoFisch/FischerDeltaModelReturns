# Can a continuous current carry the entire network’s missing quarter-hour flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-stream-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Five smooth versions of the same correction failed a whole-grid numerical check and the peak current test.

## Question

Can a distributed transport correction preserve every section and remove the tangential jumps of the triangle graph?

## Method

Keep the geometric graph solution and every edge-integrated flux. Use the original mesh first. Within each triangle build a local linear streamfunction from its constant recovered transport, keeping endpoint differences rather than requiring a globally single-valued scalar. Adjacent triangles can use different scalar offsets across islands. Replace the scalar with a cubic split into three pieces at the centroid, sharing every vertex gradient and each edge-midpoint normal derivative. Its rotated gradient is a continuous vector field with zero divergence. Preserve the prescribed endpoint differences so no edge flux changes.

Try area-weighted endpoint transport, simple incident-triangle mean and zero endpoint gradients. At non-opening banks remove the normal component and fix corner nodes when tangents disagree. Use a common midpoint tangential velocity based on neighbouring cell averages, or a simple average of the endpoint vectors. At open sea and channel ends check pointwise and integrated transport separately. Include gradients and continuity tests on independent samples of shared edges, spokes and interior points.

Compare every new centroid estimate at the earlier hidden original-grid quarter hours under hourly and four-hour spacing, with and without the exact synthetic tide inputs used in the prior test. Apply a full edge and velocity audit on the original grid before advancing to finer-grid geometry. Keep directional and peak losses, including the possibility a smooth correction causes worse interior velocities.

## Measured

Require edge flux identity to 10⁻⁶ m³/s, a continuous transport trace within 10⁻⁷ m²/s, no added bank leak and divergence within 10⁻⁶ m/s. Require region and neighbourhood velocity improvements against both raw baselines without an increase of 0.001 m/s or more in either the peak or 99th percentile. Do not transfer a failed candidate to more expensive meshes as though it succeeded.

## Results

Each version uses cubic streamfunctions with shared boundary derivatives. The known-tide hourly area-weighted case gave a conservative edge flux discrepancy bound of 0.0134 m³/s against the required 0.000001 m³/s.

The whole-grid calculation could not certify continuity. The fitted profiles did not beat the peak current criterion at either input spacing.

## Physics

Numerically unstable triangle coordinates can defeat a mathematically continuous formula. Sharing derivative values at adjacent cells also changes interior speeds.

## Prediction

This test has no field validation. It assesses only the added current against earlier simulated snapshots.

## Decision

Reject this formulation at whole-grid scale. Separate numerical conditioning from physical errors before considering other meshes.

## Limitations

This numerical current interpolation is assessed against a known forced pressure model and a fully wet subset. It is not a measurement or a wetting and drying validation.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this formulation at whole-grid scale. Separate numerical conditioning from physical errors before considering other meshes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-stream-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-stream-20261229.json)
