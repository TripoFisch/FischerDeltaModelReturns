# Can the same cubic tide correction work on a very narrow triangle?

Do long and thin triangles explain the failed whole-grid continuity checks and high velocities?

## Design

Keep the original area, mean and zero choices as failed controls. Recompute the identical piecewise cubic in normalized coordinates on a fixed reference triangle. Transform every physical potential derivative by the affine Jacobian. Derive the complete physical gradient at each edge midpoint, including its normal transport from exact integrated flux, before taking the normal derivative in reference coordinates. Check against the original polynomial, including centroid velocities and rejected bounds. Use the complete original mesh subset and no second grid.

Locate the highest speed errors, narrowest cells and maximum trace residual. Report triangle numbers, aspect, depth, station adjacency and frame rather than smoothing them away. Control with a simultaneous translated and rotated manufactured element and compare the solution across near-singular and regular geometry. Test integration across the fixed shared edge orientation.

## Evidence and decision

Require the same flux, divergence and velocity gates, including the 0.001 m/s peak allowance. A roundoff improvement cannot excuse a physical speed spike or an unwanted local reversal.

## Calendar and protection

Use the original survey, shoreline refinement and full grid exactly as archived in the previously studied mixed pressure forcing. Use only the existing 15-minute input series at rows 97 to 593 inclusive on all three grids. Keep all remaining rows out of the new score. These are historical modelled discharge inputs and synthetic tide, without an observational forecast claim. No external calls, 2025, C97, changes to earlier studies or deployment. Use a single CPU and 3 GiB on the local Proxmox guest.

## Limits

The finite element conditioning test addresses coordinate sensitivity, not whether the underlying redistribution models real channels.
