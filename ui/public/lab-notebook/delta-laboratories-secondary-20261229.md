# Can independent turbulent exchange in the two directions protect the weakly stratified runs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-secondary-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Adding independent transverse spreading left the October failure intact.

## Question

The same horizontal and vertical diffusion scale suppresses the gravity current when the cross section should retain two unequal layers.

## Method

Use a diffusion step only on the cross-stream coordinate to supply the remainder between the depth-averaged mixing scale and the transverse 0.15 H u* value. Verify implicit or analytical wall treatment, scalar mass and convergence. Compare adding diffusion only on buoyancy versus on velocity as well. Keep the original gravity-current calculation, test resolution, refine splitting time and preserve any reversal in preference.

## Measured

Use the surveyed hydraulic inputs and code checks from the Lyon comparison. The 20 bins are discharge coordinates. Treat plane geometry and travel as a rectangular approximation. Enforce scalar inventory and range, positive time, closed walls, tier averages and grid tests. Use direct observed EC at 25 °C. Report station-by-station RMS and depth and mean separately. Compare to the original complete-mixing and passive controls at the same bins. No field-derived fit. A failure at one survey prevents a universal transfer.

## Results

Adding transverse scalar exchange changed the primary errors from 28.96, 40.14 and 123.45 to 28.46, 39.92 and 123.74 µS/cm. Exchanging momentum too gave 28.51, 40.16 and 123.99.

Refining the split clock left the last set unchanged at the displayed precision.

## Physics

Cross-channel diffusion alone cannot produce the missing vertical velocity structure.

## Prediction

The changes are small compared with the measurement and source sensitivities.

## Decision

Do not add the split operator to regional calculations.

## Limitations

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-secondary-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-secondary-20261229.json)
