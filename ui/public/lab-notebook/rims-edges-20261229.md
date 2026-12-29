# Can the Bay grid retain every surveyed shoreline segment with fewer interior vertices?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-edges-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Removing vertices away from the shore retained every boundary edge of the connected NOAA grid.

## Question

Can we simplify the existing NOAA survey from the inside while leaving the shorelines and islands fixed?

## Method

Start from the static archived January 2021 mesh and the documented regional cut. Preserve a reference with the full cut and report the four excluded triangles separately, then use the largest finite-edge connected component as the pressure domain. Isolated and point-only islands cannot carry finite face flux. Preserve every exterior boundary segment and all mixed or dry triangles exactly. Preserve every vertex used in the current coarsened model that belongs to this connected support.

Try a local cavity retriangulation. Select a set of removable interior vertices that are pairwise non-adjacent, order each surrounding ring geometrically and replace each star by a constrained triangulation of that polygon. No inserted vertices, changed shores or imposed station shifts. Skip a cavity if its geometry is invalid or a safe triangulation cannot be constructed. Keep a ledger of skipped vertices, removed vertices, element quality, boundary pairs, station eligibility and timing. Compare the uncoarsened support, the original coarsened support and the edge-preserving candidate on the same inputs.

Second independent alternative. Keep a first ring of interior vertices adjacent to shoreline, wet-dry and island protection nodes. Otherwise repeat the identical rule. Check whether the physical handoff, direct gauge interpolation, map-water path or depth integral changes. At every site compare the same wet polygons as in the earlier study. Account separately for mathematical point search failure and real geometric failure. Keep the old twelve-candidate check available even if the exact fallback passes.

## Measured

Require no positive-area omission or addition above 0.1 m² against the main component, no changed survey boundary edges, and a single edge-connected domain. All ten original placements must satisfy the strict 150 m water-path rule and access live pressure degrees of freedom. Preserve positive unblocked ocean and Delta handoffs. Compare every explicitly excluded triangle centre with the fine grid and map probes. No newly covered island probe or mapped exclusion centre. Require agreement of exact and independent centroid location.

For useful simplification remove at least one quarter of the fine nodes and preserve nominal positive volume within one percent of the connected original. Report any disagreement with the independent historical map, mixed cells, wet prism totals, inactive elements, gradients, smallest area and aspect ratio. Geometry or speed alone cannot authorize a forecast change.

## Results

The earlier simplification lost 6.99 km² and added 7.76 km². Both new geometries eliminated those differences, retained the ocean and eastern openings and passed all ten station placements.

The original connected 53,626 vertices reduced to 10,554 or 13,998 with an extra ring along the shoreline. The worst shape ratio fell from about 34,804 on the earlier simplification to 10.44 or 8.92. The new grids covered none of the 40 previously excluded centres.

## Physics

A fixed perimeter prevents a new diagonal from cutting across a source channel. The source footprint can still span land or omit wet ground.

## Prediction

No geometry metric validates the stage or current prediction.

## Decision

Carry both alternatives to the registered storage and measurement tests. Keep the later explicit-island limitation visible.

## Limitations

The reference survey is a published model mesh. Its finite footprint is one representation of water. Older source dates, shoreline resolution and explicit regional cuts can remove true water regardless of the numerical checks.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry both alternatives to the registered storage and measurement tests. Keep the later explicit-island limitation visible.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-edges-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-edges-20261229.json)
