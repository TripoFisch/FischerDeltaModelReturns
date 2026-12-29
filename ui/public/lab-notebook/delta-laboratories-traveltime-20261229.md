# Is the cross-channel overturn too synchronized?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-traveltime-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A distribution of travel times improved the weak-mixing calculation on all three field days.

## Question

A single travel time sends every parcel to the opposite bank together. Slow bank water and faster core water can smear the front.

## Method

Compute passage times with positive velocities, with relative variance 0.04 or 0.16 as design stresses. Sample log-normal area speeds with normalized mean one, weight by flux. Check independent equal-area two-path speeds, no spread and Gaussian quadrature refinement. Preserve the same volume and source import. Rerun primary and weak mixing cases and compare all shifts on the same field bins. These stresses are not the published velocity shape factor, which also contains depth variation.

## Measured

Use the surveyed hydraulic inputs and code checks from the Lyon comparison. The 20 bins are discharge coordinates. Treat plane geometry and travel as a rectangular approximation. Enforce scalar inventory and range, positive time, closed walls, tier averages and grid tests. Use direct observed EC at 25 °C. Report station-by-station RMS and depth and mean separately. Compare to the original complete-mixing and passive controls at the same bins. No field-derived fit. A failure at one survey prevents a universal transfer.

## Results

With 40% relative speed spread and 243 flux-weighted points, the 24-level weak-mixing errors were 25.26, 44.57 and 91.74 µS/cm. The synchronized case gave 25.71, 50.56 and 102.97.

In October, 81 points gave 91.84 and two speeds gave 98.51. With the original turbulent exchange the same broad spread gave 123.09.

## Physics

The source fraction is conserved at every passage time. Smearing the contact age is promising only in conjunction with suitable vertical exchange.

## Prediction

These are midpoint quantiles of a log-normal speed distribution. The 40% spread is a sensitivity case, not an observed channel property.

## Decision

Test another turbulence rule and whole-sensor exclusions before carrying the travel-time idea elsewhere.

## Limitations

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

Registered after inspecting the three French campaign contrasts. These are exploratory laboratory-to-field tests. The section-average flow and temperature contrast can change during passage. Survey-average density assumes the upstream water persists. The authors report potential calibration uncertainty around five percent. Never pool the three days as independent Delta stations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-traveltime-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-traveltime-20261229.json)
