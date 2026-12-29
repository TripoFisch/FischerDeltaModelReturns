# Does overturning move the wake to the right depth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-depth-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Depth-resolved transport lost more opposing currents. A two-part return reduced fast-wake error but missed 83% of the near events.

## Question

Water turning back near the bed carries a different history than the water above. Can vertically resolved energy transport preserve more signs?

## Method

Redistribute each layer flux equally to its two neighbouring internal shear interfaces. At the bed and surface give the full neighbouring layer to its sole internal interface. Use the corresponding interface volume when forming donor densities, with half the two bracketing vertical fluxes across each boundary. Reconstruct the molecular-memory mixing speed using energy per interface volume. Compare with the same volume treatment without drift, then with mean drift. Also try transporting by the balanced two-slab return flow.

## Measured

Compare the unaltered balanced 24-level full transport to the balanced common-speed projection at the identical clocks. To advance beat both controls and the fixed-position molecular-memory case in both speed regimes and zones. Demand nonnegative dissipation with maximum discrete energy error under 1e−10 square metres per square second. For each law retain lower-minus-mean RMS error, signed opposing-flow hits and false alarms at 2%, 5% and 10% of imposed speed, and unique matched turns with unmatched turns charged one quarter cycle. Primary threshold 5%. Keep the 0.5 to 1.5 diameter annulus separate from the more distant fluid. Check the high image-weight subset. Require lower error, no detection losses, no extra false alarms and no worse penalized timing in either direction in both zones, mean constraint to 1e−12 m/s, finite flow and stable refinement before carrying a law forward. No deployment. Reject any case with mass closure, normalized transport or sampled mean defects above 1e−10, and reproduce the prior full and common baselines. Keep the vertical pressure and bed budgets, verify a discrete stored energy ledger below 1e−10 m²/s² with nonnegative transfers from shear to unresolved energy to dissipation. Check zero input, axis swap and step refinement at 4 and 8 substeps. Reject a better mean error if accompanied by missed events. Require a nonnegative transported store, disturbance-free uniform energy to within 1e−10, closed boundary-adjusted energy balance below 1e−10 m²/s² per layer and a total outflow step fraction ≤0.8, allowing round-off. Compare four and eight substeps, including open flux and drift. Any isolated gain remains developmental.

## Results

Using thicker end volumes without drift gave 3.233 mm/s in the faster near wake. Transport on the full changing velocity profile gave 3.249. The corresponding correct counts were 2,281 and 2,248 of 9,138.

The two-part carrier gave 2.987 mm/s near the island and 1.614 farther out. Only 1,530 opposing pairs were correct. With no turbulent storage the full-flow control recovered 4,274 pairs at a cost of 24,702 false calls. The common-flow control recovered 2,666 with 12,417 false.

The slower near-wake RMS values were 0.603 mm/s on the full depth-resolved case and 0.610 with two parts. With two parts the two turn penalties grew to 1.053 and 0.746 seconds from 0.976 and 0.627 in the stationary reference.

## Physics

The transport uses the same horizontal and vertical water fluxes as the corresponding momentum approximation. A conservative projection of those fluxes need not preserve thin reversing layers.

## Prediction

The step sensitivity in the faster wake was 0.267 mm/s for depth transport and 0.043 for the two-part alternative. Neither retained enough correctly oriented events.

## Decision

Reject both replacements. A change in the spatial distribution of mixing alone is insufficient.

## Limitations

Use only the two earlier laboratory development records from Paul M. Branson at UWA, DOI 10.26182/wzfp-n564. Keep 24 layers, sampled elevations, matched streamwise layer contrast, complete wet columns and image sensitivity unchanged. Start Run24 at zero and evaluate from 342 seconds, Run21 at second 42 after both gaps, evaluate from second 344. The camera measures a finite part of the tank. No new views of Run09, no real-world forecast or salinity claim.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-depth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-depth-20261229.json)
