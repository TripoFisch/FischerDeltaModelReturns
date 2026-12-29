# Can a constrained nodal correction preserve every prior contact and recover the local direction?

Can enforcing a uniform normal velocity across six new openings stop spurious opposing currents without changing the old face discharges?

## Design

The compact-grid opening test with combined currents found 23 wrong-direction launch points in 150 contacts. Use only those 25 hourly snapshots per mesh as development. Hold the remaining hour samples of the December archive out for a new frozen transfer. Keep the old field, signs, edge tags, forcing and mesh unchanged.

Project the nodal velocity vector onto the constraint that both endpoints of each added face have the previous mean normal velocity. Preserve every boundary edge normal mean including land, sea and old crossings. Freeze the nodal vector on old open and legacy faces first. Permit changes at the endpoints of the new edges and one to three nearest rings of boundary vertices. Use minimum Euclidean norm. If pinned vertices conflict, report the location, then release only that extra nodal constraint while still holding their edge means. Compare with the unconstrained normal projection as a failure control. No smoothing of channel flows.

Measure old boundary midpoint flux changes, maximum added speed, changed support, normal direction within each opening and one metre inside at the existing contact. Separately integrate the linear depth times linear velocity, compare against the midpoint convention, and measure the absolute change to internal face fluxes on triangles touching a moved vertex. Repeat after rounding the output field to single precision.

## Evidence and decision

Require all prior crossing integrals within 0.0001 m³/s plus 0.00001 times target, no land or ocean change beyond that tolerance, no launch or face reversal, no contact relocation and no increase in maximum corrected speed above 10%. Select the smallest feasible patch with fixed old endpoints. If only a relaxed case qualifies, keep it exploratory. A constrained solution that changes adjacent interior flow requires separate continuity tests.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

Flattening velocity can suppress real cross-currents. These synthetic boundary tests address a numerical inconsistency in the prescribed response only.
