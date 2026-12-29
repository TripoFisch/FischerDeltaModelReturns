# Can mixing travel downstream with the wake?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-drift-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Carrying energy with the mean flow barely shifted slow-wake error and lost correct reversals at both speeds.

## Question

The previous calculation kept the energy of motion below the grid scale at the camera location where it formed. Does carrying it with the mean flow restore opposing currents near an island?

## Method

Keep the pressure and stress solution including molecular energy decay. Carry each stored interface energy as an upwind scalar on the projected depth-mean horizontal faces before each stress solve. Inflow at the edge of the camera uses the closest interior energy density. Track net open flux, supply, losses and storage. Compare with identical stationary energies and both fluid-only controls.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls and the fixed-position molecular-memory case in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets, verify a discrete stored energy ledger below 1e−10 m²/s² with nonnegative transfers from shear to unresolved energy to dissipation. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events. Require a nonnegative transported store, disturbance-free uniform energy to within 1e−10, closed boundary-adjusted energy balance below 1e−10 m²/s² per layer and a total outflow step fraction ≤0.8, allowing round-off. Compare four and eight substeps, including open flux and drift. Any isolated gain remains developmental.

## Results

With eight substeps the slower near-wake error changed from 0.6025 to 0.6023 mm/s and the outer error from 0.4025 to 0.4027. Correctly oriented cases fell from 3,852 to 3,827 of 5,363. The corresponding false count rose from 2,287 to 2,288.

The faster near-wake error rose from 3.227 to 3.243 mm/s. Outer error improved from 1.638 to 1.633. Correctly oriented near cases fell from 2,297 to 2,282 of 9,138. The RMS change on doubling substeps was 0.240 mm/s across the recorded field.

Across all tested laws the constant-concentration imbalance was below 5.8 × 10⁻¹⁴. The transport residual was below 1.4 × 10⁻²¹ m²/s² per step. The full energy budget closed to within 9.3 × 10⁻¹³ on the rounded tables. The maximum outgoing fraction was 0.8.

## Physics

Open boundary import lets stress dissipate more energy than it generates locally. The inventory therefore includes transport as well as stress. The earlier report assumed no imports, and the check was corrected to distinguish stress contribution from final energy.

## Prediction

The operator remained conservative but the changes in error were smaller than the sensitivity to step size in the faster wake. Correctly signed motion did not recover.

## Decision

Reject transport by the mean current alone as the explanation for lost reversals.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-drift-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-drift-20261229.json)
