# Is the Emmaton gauge in a widening mouth or a uniform channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/decker-mouth-20261229.html) · Bay-Delta river hydraulics · 2026-12-29 · blocked

All 20 transects close under a nearest-axis rule. The widened mouth shifts the inferred inventory position by about 235 modeled metres. Its prediction effect is untested.

## Question

Does the distribution of water between the pier and the main river explain part of the early error?

## Method

The 15 bounded survey sections stop at 72.5% of the mapped 495 axis, before the pier at about 78.8%. Resolving the mouth requires a geometric rule. Use the earlier twenty section centres and normals in 10 m DWR terrain, sampled every 5 m. At each level from 0 to 3 m in 0.125 m steps, use the continuous wet interval about the axis. Where it reaches another branch, stop at the nearest-axis partition among 495 and adjacent 494, 433 and 434. Count those artificial sides and retain their uncertainty. Do not flood across a dry levee or enter a second branch.

Require all twenty sections bounded at all levels, the sensor and centreline in the assigned waters, no stage extrapolation and positive surveyed inventories. Check the projected normal at the gauge itself, nearest reach, assigned left strip and measured bed. Retain the previously supported geometric coordinate if a required check fails. Time-varying geometry comes from current solved volume alone. The old and registry positions are paired controls.

For uniform-volume solver cells, compute a possible sampling coordinate from the modeled length times the fraction of surveyed wetted volume above the gauge. Approximate the integral with the twenty equal-length intervals, including the fraction of the interval containing the pin. Compare a fixed one-metre cross section and stage-dependent volume. As an alternative calculate a left-bank transit coordinate with the same normalized integral of local strip area divided by its Manning conveyance fraction. Use that alternative only if the pin itself is in the left third at every sampled level. Apply all three operators to the same solved water and tracer at the old pin and at the registry pin. Do not change the water or concentration in any cell.

Recover original samples to 1e-8 µS/cm from the six native cell centres and verify the registry control. Invalid bounds block interpolation. Keep all dynamic sampling within the bracketing native cells, and require full support and a passing result at both pins. Require the usual regional, competitor, timing and error rules plus four full-period gains relative to the registry extraction. Stress against ±3% readings and a dropped influential reading. Even a positive test cannot independently validate the geographical partition. This changes a measurement convention only, so no vertical claim.

## Measured

Check wet continuity, ownership and support over six historical stage histories at both map pins. Prediction checks remain pending.

## Results

Fifteen of the original twenty sections had bounded banks. The final five were open, including the part of the channel sampled by the pier. A nearest-axis partition bounded all twenty at 25 levels between zero and three metres.

Both available position definitions remained in the left third at every level. At one metre the registry point maps to about 765 m by water volume and 771 m by left-side travel time, compared with 1,001 m by distance.

Automatic approval review blocked transfer of the separate prediction-extraction script to the local compute guest. The score test was not run. No result in this study uses either alternative operator.

## Physics

A mathematical allocation of an open mouth changes the inventory above the pier. It does not verify the true location of a velocity front.

## Prediction

No errors, wins or timing changes have been attributed to this operator.

## Decision

Retain the geometry survey, leave the station test pending and keep the existing sampling location.

## Limitations

The mouth has no measured border. A nearest-axis partition approximates tributary ownership, and cannot identify a real velocity distribution. Control all location sensitivity before comparing errors.

These development windows were examined previously. Historical forcing can include reconstructed values. No protected holdout or production change.

## Reproduction

Use ownership.py after the six terrain runs and read ownership.json for the complete grid. A second performance test remains unrun.

## Record history

- 2026-12-29 · Registered the physical hypothesis, controls and checks before calculation.
- 2026-12-29 · Retain the geometry survey, leave the station test pending and keep the existing sampling location.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/decker-mouth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/decker-mouth-20261229.json)
