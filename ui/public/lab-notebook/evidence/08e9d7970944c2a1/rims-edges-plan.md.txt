# Can the Bay grid retain every surveyed shoreline segment with fewer interior vertices?

Can we simplify the existing NOAA survey from the inside while leaving the shorelines and islands fixed?

## Design

Start from the static archived January 2021 mesh and the documented regional cut. Preserve a reference with the full cut and report the four excluded triangles separately, then use the largest finite-edge connected component as the pressure domain. Isolated and point-only islands cannot carry finite face flux. Preserve every exterior boundary segment and all mixed or dry triangles exactly. Preserve every vertex used in the current coarsened model that belongs to this connected support.

Try a local cavity retriangulation. Select a set of removable interior vertices that are pairwise non-adjacent, order each surrounding ring geometrically and replace each star by a constrained triangulation of that polygon. No inserted vertices, changed shores or imposed station shifts. Skip a cavity if its geometry is invalid or a safe triangulation cannot be constructed. Keep a ledger of skipped vertices, removed vertices, element quality, boundary pairs, station eligibility and timing. Compare the uncoarsened support, the original coarsened support and the edge-preserving candidate on the same inputs.

Second independent alternative. Keep a first ring of interior vertices adjacent to shoreline, wet-dry and island protection nodes. Otherwise repeat the identical rule. Check whether the physical handoff, direct gauge interpolation, map-water path or depth integral changes. At every site compare the same wet polygons as in the earlier study. Account separately for mathematical point search failure and real geometric failure. Keep the old twelve-candidate check available even if the exact fallback passes.

## Evidence and decision

Require no positive-area omission or addition above 0.1 m² against the main component, no changed survey boundary edges, and a single edge-connected domain. All ten original placements must satisfy the strict 150 m water-path rule and access live pressure degrees of freedom. Preserve positive unblocked ocean and Delta handoffs. Compare every explicitly excluded triangle centre with the fine grid and map probes. No newly covered island probe or mapped exclusion centre. Require agreement of exact and independent centroid location.

For useful simplification remove at least one quarter of the fine nodes and preserve nominal positive volume within one percent of the connected original. Report any disagreement with the independent historical map, mixed cells, wet prism totals, inactive elements, gradients, smallest area and aspect ratio. Geometry or speed alone cannot authorize a forecast change.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

The reference survey is a published model mesh. Its finite footprint is one representation of water. Older source dates, shoreline resolution and explicit regional cuts can remove true water regardless of the numerical checks.
