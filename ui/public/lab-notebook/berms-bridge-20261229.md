# Can a single neutral node restore a missing island passage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-bridge-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Three of five screened island passages met all geometric return tests across all meshes.

## Question

Can a branch crossing the Bay boundary twice retain its physical middle route and both handoffs without changing the existing single-cut interface?

## Method

The 2.96–3.06 km channel 442 gap is visible as open water on the 2022 aerial. The current network transport API retains only one cut per element. Split only a channel with both ends already owned, exactly two physical transitions and a supported interior stretch, using one new degree-two point in its outside interval. Keep its two children in order with the original endpoints. Add no external water, tracer, control, gate or storage at the new point. Give each child a single cut. All tests are on a copy. Keep the parent channel identifier and coordinate as the basis for reassociation.

Apply the same rule across all 553 lines. Require a verified, simple alignment, at least 60 m between transitions, at least 95% mapped water and at least 95% overlap with original DWR gap support within 60 m, on all three meshes. Verify the centerline actually approaches each contact. Reject any case that would change a gate or pool endpoint, violate coordinate ordering or alter a non-candidate contact. Keep controls on meshes and branches that fail selection. Test the exact midpoint and internal splits at one-third and two-thirds of the supported gap.

Use the production network_to_mesh and add_cut_edges on the child geometry. Try first the ordinary sampling, then an alternative with the projected intersection fractions and existing interior launch position retained. A second alternative admits only children whose new crossings have unambiguous unlocked faces, actual supplementary return contact on those same faces, agreement of midpoint and return ownership, and no change to existing face claims. Record all losses and rejected alternatives.

## Measured

Require the existing junctions and ordered existing cuts to stay identical, each supplementary mouth to have the right reciprocal edge, and no increase in overlap or omission of mapped water. At least half the original omission must be removed on every grid for a candidate. Check projection and roundoff errors. No automatic use in forecasts, release files or other studies.

## Results

One internal point gives each child a single cut. Three choices of that point retained the existing junctions, ordered cuts and all old face claims for channels 442, 464 and 528.

Precise intersections reduced original-grid missing length from 5,596 to 1,786 m with unchanged overlap. On the other meshes the missing length fell from 5,230 to 1,513 m.

Uncorrected sampling added small overlaps. Channels 463 and 543 failed at least one reciprocal edge check. The subsequent native transport test found that an internal point can stop dispersion.

## Physics

Geometry alone favors a continuous route. Adding a true junction is a physical change even if the water budget balances.

## Prediction

No forecast change or measured transport skill.

## Decision

Retain the three geometric candidates. Use the later engine test for the choice of topology.

## Limitations

An artificial degree-two transport node can preserve the parent geometry and maps, but a production network split would require consistent field files, advection and volume checks. This is an interface experiment, not a new solver or a forecast score.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the three geometric candidates. Use the later engine test for the choice of topology.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-bridge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-bridge-20261229.json)
