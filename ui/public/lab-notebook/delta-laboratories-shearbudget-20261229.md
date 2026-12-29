# Does stratification limit the amount of turbulent mixing available after two rivers meet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-shearbudget-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Suppressing turbulence with the computed density difference damaged two field days.

## Question

A constant depth mixing rate can dissipate overturning too fast during a slowly moving, stratified flow. A fixed reduction improved total error but hurt the spring vertical component.

## Method

Use the cross-section weighted mean excess of bottom over surface density in the computed profile as a bulk restoring force. Compare local stable-column means with the signed section mean clipped at zero. Divide by the shear scale u*² and use a bulk Richardson suppression 1/(1+5Ri)² and 1/(1+5Ri)³ for momentum and scalar. Respect molecular floors. Keep 20 s updates plus 5 s refinement, reference grid and 12/48 checks at the nominal setting. Retain the full no-density test, and a sign-reversed density sensitivity. Compare numerical ledger and velocity stability.

## Measured

Use the surveyed hydraulic inputs and code checks from the Lyon comparison. The 20 bins are discharge coordinates. Treat plane geometry and travel as a rectangular approximation. Enforce scalar inventory and range, positive time, closed walls, tier averages and grid tests. Use direct observed EC at 25 °C. Report station-by-station RMS and depth and mean separately. Compare to the original complete-mixing and passive controls at the same bins. No field-derived fit. A failure at one survey prevents a universal transfer.

## Results

The bulk feedback gave 36.75, 104.46 and 143.39 µS/cm at 24 levels. The local stable-column approximation gave the same values to two decimals.

Refining the feedback interval gave 36.82, 103.64 and 143.94. Increasing depth resolution to 48 yielded 37.22, 99.41 and 135.32, still worse than the primary calculation in all three surveys.

## Physics

The velocity scale in the feedback law is not a direct measure of the turbulence maintaining the contact.

## Prediction

Convergence and predictive performance both constrain this change.

## Decision

Do not transfer this suppression law. Preserve the grid sensitivity.

## Limitations

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-shearbudget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-shearbudget-20261229.json)
