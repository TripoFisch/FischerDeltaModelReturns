# Which current should set the bed stress when the tide turns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-delft-reversal-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the lower current directly in place of the section speed failed in the Dutch flume. The average error in the inland limit rose from 3.19 to at least 24.54 km on the fine grid.

## Question

At slack water the average current can be zero even while the lower layers are moving. Can near-bed motion explain why the moving layers get the travel closer but miss the inland limit?

## Method

Keep the eight moving layers and mixing memory of variant 14. In variant 17 use the bottom layer speed to drive turbulence with the original relaxation time rule. In 18 replace the linear bed term by semi-implicit quadratic resistance using the last accepted bottom speed. In 19 apply both changes. Use the original Chézy coefficient throughout as a sensitivity scale, with no fit to concentration or endpoints. Reuse the 35 original density, moving and memory controls on both grids and rerun case 4 for agreement. Test zero salt and zero density contrast.

## Measured

Score the same 35 maximum and 32 minimum and swing distances per grid in prototype kilometres. Require all settled and bounded, mass and volume checks as before, all three errors below density control 6 on both grids. Report tradeoffs against 14 as well. Keep all failures in the record. Do not transfer any coefficient to the Bay.

## Results

All 210 new runs finished. On each grid 34 of 35 reached the settling criterion with turbulence driven by the lower current. The other two variants each settled in 35. Concentration stayed between zero and one. The largest relative salt residual was 7.07 × 10⁻⁹ and the volume discrepancy stayed below 1.73 × 10⁻¹⁴.

At 250 m, using the bottom speed to drive mixing gave average errors of 24.54, 31.57 and 5.73 km for maximum penetration, retreat and travel. Quadratic bed drag gave 26.25, 32.20 and 4.43 km. Both changes together gave 33.99, 42.04 and 5.76 km.

The 500 m inland limit errors were 25.13, 26.49 and 34.29 km. At 250 m, quadratic drag helped only 3 of 35 maximum positions and none of 32 minima against the moving layer control with memory. One case rerun at both spacings reproduced each of the three previous controls.

## Physics

A coefficient inferred for the whole section is a poor proxy for local resistance in this calculation. The changes also alter how much momentum is dissipated. This test does not isolate the effect of timing alone.

## Prediction

No proposed variant improved the three distances on either grid. Conservation checks passed even when the salt front was in the wrong place.

## Decision

Reject the direct substitutions. Separate the timing of near-bed stirring from the strength of total dissipation in a new experiment. Seek paired observations at multiple depths.

## Limitations

The local current and the bulk current can differ in both amplitude and phase. The experiment held the same roughness scale without a measured profile at the bed.

The bulk Chézy coefficient does not identify local bed roughness. The lower layer speed is an experimental proxy. This changes only the division of prescribed flow by depth and the salt it carries. Endpoint data from a previously studied flume do not establish the field velocity profile.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-delft-reversal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-delft-reversal-20261229.json)
