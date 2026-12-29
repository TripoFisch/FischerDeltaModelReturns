# Can a constrained nodal correction preserve every prior contact and recover the local direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-pin-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

No tested neighborhood fixed the launch direction while respecting both the earlier forcing and the speed limit across all three layouts.

## Question

Can enforcing a uniform normal velocity across six new openings stop spurious opposing currents without changing the old face discharges?

## Method

The compact-grid opening test with combined currents found 23 wrong-direction launch points in 150 contacts. Use only those 25 hourly snapshots per mesh as development. Hold the remaining hour samples of the December archive out for a new frozen transfer. Keep the old field, signs, edge tags, forcing and mesh unchanged.

Project the nodal velocity vector onto the constraint that both endpoints of each added face have the previous mean normal velocity. Preserve every boundary edge normal mean including land, sea and old crossings. Freeze the nodal vector on old open and legacy faces first. Permit changes at the endpoints of the new edges and one to three nearest rings of boundary vertices. Use minimum Euclidean norm. If pinned vertices conflict, report the location, then release only that extra nodal constraint while still holding their edge means. Compare with the unconstrained normal projection as a failure control. No smoothing of channel flows.

Measure old boundary midpoint flux changes, maximum added speed, changed support, normal direction within each opening and one metre inside at the existing contact. Separately integrate the linear depth times linear velocity, compare against the midpoint convention, and measure the absolute change to internal face fluxes on triangles touching a moved vertex. Repeat after rounding the output field to single precision.

## Measured

Require all prior crossing integrals within 0.0001 m³/s plus 0.00001 times target, no land or ocean change beyond that tolerance, no launch or face reversal, no contact relocation and no increase in maximum corrected speed above 10%. Select the smallest feasible patch with fixed old endpoints. If only a relaxed case qualifies, keep it exploratory. A constrained solution that changes adjacent interior flow requires separate continuity tests.

## Results

An unconstrained endpoint projection corrected the six face directions. It changed 275 previously prescribed boundary-edge means on the original grid across the first 25 time points.

Restricting or releasing old endpoint pins did not find a common passing neighborhood. A two-ring original-grid solution met the 10% speed threshold, but that same reach on the full grid raised peak speed by 57%.

Across these candidates, a single original-grid triangle acquired as much as 4,893 m³/s of local imbalance. This quantity is the change in discrete face transport, not a measured flow.

## Physics

Changing one shared velocity node can alter several unrelated faces. Holding boundary means alone does not preserve the interior volume budget.

## Prediction

No operational or observational performance gain was measured.

## Decision

Reject this nodal repair. Test a correction with zero normal contribution on every neighboring face.

## Limitations

Flattening velocity can suppress real cross-currents. These synthetic boundary tests address a numerical inconsistency in the prescribed response only.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this nodal repair. Test a correction with zero normal contribution on every neighboring face.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-pin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-pin-20261229.json)
