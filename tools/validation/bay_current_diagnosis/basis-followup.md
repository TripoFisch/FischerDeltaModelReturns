# Coordinate-vector contract: confirmed inconsistency, research follow-up

This is a scoped proposal, not an implemented repair or a claim about radar skill.
The primary raw SFBOFS/radar comparison already compares east/north with
east/north. Converting it again would be wrong and cannot explain its large error.

The retained source metadata says projected coordinates `init=nad83:402`, but
true eastward/northward current components. `fvcom/mesh.py` preserves the source
XY plane; `fvcom/fields.py` preserves EN components. ROMS `grid.to_rho` explicitly
rotates native grid currents into EN, while `roms/mesh.py:build` fits its geometry
into the Bay partner's XY plane. No subsequent vector-basis conversion accompanies
that geometry conversion.

The inconsistency reaches several consumers:

- `crates/fdmr-compute/src/mesh/mod.rs:sample_at` and `advance_floating`, and
  `mesh/adaptive.rs:local_velocity`, use those components as XY displacements.
- Wind and Stokes drift are added in the same native displacement path. Current
  views, backward tracing and flow particles share the same vector convention.
- `python/fdmr_plugins/fvcom/flux.py:edge_flux` dots the stored components against
  projected XY edge normals. `correct.py:match` constructs potential gradients in
  XY and adds them directly to source EN components, including the surface views.
- `python/fdmr_runner/coast.py:bay_flows` and `bay_edge_flows` inherit that flux
  convention. The coast and Bay must change together at their shared boundary.
- `docs/format.md` describes XY for moving particles but EN for the stored vectors.

The earlier retained affine estimate near the Gate gave an approximately
-0.279 degree east-vector angle. That estimate is not an exact CRS Jacobian and
must not be used as a fitted corrective rotation. This bookkeeping effect is
small compared with the roughly 0.5m/s near-Gate radar discrepancy.

The next bounded experiment should first verify the exact declared CRS against
source node coordinates, then compare its Jacobian with independent geodesic
one-metre EN displacements. Let J map local physical EN velocity to XY velocity.
For an exact metric-aware contract, displacement velocity is J*u; physical water
volume density per projected area is H/det(J), and the conservative planar
transport is J*(H*u)/det(J). Converting only the velocity while leaving volume and
flux metrics implicit is not an exact solution. Pure rotation is also insufficient
when projection scale is retained. No datum or EPSG code should be guessed from
the short source label without verifying the declared projection.

A research carrier should explicitly name its basis, units and metric and make
old readers reject unsupported semantics. It should preserve EN source caches and
observation comparisons, apply one conversion at a declared carrier boundary,
carry the same convention through Bay/coast currents, every view and wind/waves,
and invert the transform only for EN observations. Manufactured identity,
90-degree rotation, uniform scale and nonuniform-map cases should verify vector
motion, round trips, reciprocal shared-edge discharge, volume continuity and
constant physical fields. Python/native/WASM parity and the unchanged matched
dye controls are required before live format changes. This turn deliberately
stops at diagnosis because a runtime-only patch would leave inconsistent fluxes.
