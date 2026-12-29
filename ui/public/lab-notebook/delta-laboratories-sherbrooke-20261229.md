# Can the density mechanism predict any circulation in Sherbrooke’s equal-density controls?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-sherbrooke-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The symmetric Sherbrooke junction exposes a missing mechanical source of circulation.

## Question

Jet collision and lateral shear can generate secondary flow even when the hydrostatic density torque is absent.

## Method

Reconstruct the six 60-degree junction cases at four flow depths. Compute downstream Froude number based on opposing density and angle of separation. Apply the same vertical-plane calculation at the corresponding advective age. Include the density-feedback, zero-density and weaker shear cases without calibration. Compare sign, rank of cross-channel circulation and whether it can create secondary flow at zero contrast. Do not score missing quantitative velocities as zero.

## Measured

Use the surveyed hydraulic inputs and code checks from the Lyon comparison. The 20 bins are discharge coordinates. Treat plane geometry and travel as a rectangular approximation. Enforce scalar inventory and range, positive time, closed walls, tier averages and grid tests. Use direct observed EC at 25 °C. Report station-by-station RMS and depth and mean separately. Compare to the original complete-mixing and passive controls at the same bins. No field-derived fit. A failure at one survey prevents a universal transfer.

## Results

All three tested resolutions produced exactly zero secondary motion in both equal-density cases. The physical study found circulation even with equal densities.

In the four unequal-density runs the primary 24-level peaks were about 0.0037, 0.0074, 0.0047 and 0.0092 m/s. These are model diagnostics only.

## Physics

A hydrostatic slice with zero initial transverse speed cannot create a jet-collision vortex on its own.

## Prediction

There is no matched laboratory velocity time series here. No numerical field error is assigned to a missing measurement.

## Decision

Reject the buoyancy-only calculation as a general junction solver. Pair it with an independent mechanical source before transfer.

## Limitations

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-sherbrooke-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-sherbrooke-20261229.json)
