# Can a single neutral node restore a missing island passage?

Can a branch crossing the Bay boundary twice retain its physical middle route and both handoffs without changing the existing single-cut interface?

## Design

The 2.96–3.06 km channel 442 gap is visible as open water on the 2022 aerial. The current network transport API retains only one cut per element. Split only a channel with both ends already owned, exactly two physical transitions and a supported interior stretch, using one new degree-two point in its outside interval. Keep its two children in order with the original endpoints. Add no external water, tracer, control, gate or storage at the new point. Give each child a single cut. All tests are on a copy. Keep the parent channel identifier and coordinate as the basis for reassociation.

Apply the same rule across all 553 lines. Require a verified, simple alignment, at least 60 m between transitions, at least 95% mapped water and at least 95% overlap with original DWR gap support within 60 m, on all three meshes. Verify the centerline actually approaches each contact. Reject any case that would change a gate or pool endpoint, violate coordinate ordering or alter a non-candidate contact. Keep controls on meshes and branches that fail selection. Test the exact midpoint and internal splits at one-third and two-thirds of the supported gap.

Use the production network_to_mesh and add_cut_edges on the child geometry. Try first the ordinary sampling, then an alternative with the projected intersection fractions and existing interior launch position retained. A second alternative admits only children whose new crossings have unambiguous unlocked faces, actual supplementary return contact on those same faces, agreement of midpoint and return ownership, and no change to existing face claims. Record all losses and rejected alternatives.

## Evidence and decision

Require the existing junctions and ordered existing cuts to stay identical, each supplementary mouth to have the right reciprocal edge, and no increase in overlap or omission of mapped water. At least half the original omission must be removed on every grid for a candidate. Check projection and roundoff errors. No automatic use in forecasts, release files or other studies.

## Calendar and protection

Offline Sturgeon 2.1.3 research on the designated local model guest with a single CPU and 3 GiB memory, except the isolated public document retrieval. Earlier 2021 Bay geometry, 2022 aerial inspections, 2026 DWR map and model inputs are already approved for development. Reserve the 2005 measured discharge graph for a frozen equation test, if recoverable. No 2025, C97, USGS API calls, new operational or protected station series. Preserve all historical inputs, releases and configurations. No website, live map or production changes.

## Limits

An artificial degree-two transport node can preserve the parent geometry and maps, but a production network split would require consistent field files, advection and volume checks. This is an interface experiment, not a new solver or a forecast score.
