# Can a continuous current carry the entire network’s missing quarter-hour flow?

Can a distributed transport correction preserve every section and remove the tangential jumps of the triangle graph?

## Design

Keep the geometric graph solution and every edge-integrated flux. Use the original mesh first. Within each triangle build a local linear streamfunction from its constant recovered transport, keeping endpoint differences rather than requiring a globally single-valued scalar. Adjacent triangles can use different scalar offsets across islands. Replace the scalar with a cubic split into three pieces at the centroid, sharing every vertex gradient and each edge-midpoint normal derivative. Its rotated gradient is a continuous vector field with zero divergence. Preserve the prescribed endpoint differences so no edge flux changes.

Try area-weighted endpoint transport, simple incident-triangle mean and zero endpoint gradients. At non-opening banks remove the normal component and fix corner nodes when tangents disagree. Use a common midpoint tangential velocity based on neighbouring cell averages, or a simple average of the endpoint vectors. At open sea and channel ends check pointwise and integrated transport separately. Include gradients and continuity tests on independent samples of shared edges, spokes and interior points.

Compare every new centroid estimate at the earlier hidden original-grid quarter hours under hourly and four-hour spacing, with and without the exact synthetic tide inputs used in the prior test. Apply a full edge and velocity audit on the original grid before advancing to finer-grid geometry. Keep directional and peak losses, including the possibility a smooth correction causes worse interior velocities.

## Evidence and decision

Require edge flux identity to 10⁻⁶ m³/s, a continuous transport trace within 10⁻⁷ m²/s, no added bank leak and divergence within 10⁻⁶ m/s. Require region and neighbourhood velocity improvements against both raw baselines without an increase of 0.001 m/s or more in either the peak or 99th percentile. Do not transfer a failed candidate to more expensive meshes as though it succeeded.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

This numerical current interpolation is assessed against a known forced pressure model and a fully wet subset. It is not a measurement or a wetting and drying validation.
