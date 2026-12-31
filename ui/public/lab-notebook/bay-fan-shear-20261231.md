# Do the deep channel and shoals respond to the tide or to the slower flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-fan-shear-20261231.html) · Forecast verification · 2026-12-31 · completed

Run three tests on the same four meters. Let depth affect just tidal motion, restrict jumps between cells, or let depth affect only the background current.

## Question

Can separating the tidal signal from the residual current or reducing intercell shear resolve the opposite ebb and flood changes at Southampton?

## Method

Freeze the existing two-hour archive, four instrument positions, pier control, 4 m surveys and all admissibility criteria from bay-fan-exchange. Use the full 11–15 triangle fans on both fields. Retain the fixed-vertex edge basis because its face-integrated flux is zero and the first test identified a gain at Martinez but a loss concentrated in Southampton ebb. Reproduce the linear control and the fixed-vertex result at each resolution before comparing alternatives. This is follow-up on previously examined times.

First treat the slow background as independently prescribed by freshwater supply. Remove the trailing 25-hour time average of each velocity component before computing the bed response. Include the actual value at the partial interval boundary by linear interpolation. Preserve the original background exactly in the carrier. Second, retain the full flow forcing but charge tangential jumps of the correction across each side, including a zero correction outside the fan. Integrate squared velocity jump over each side with two Gauss points. Weight that term by edge length, centroid-to-centroid normal distance (to edge on the boundary) and the reference side depth. Use unit weight, with no locally fitted penalty. Third, allow the bed-driven change only in the common, slowly varying current instead of the tide. This is an intentionally different mechanism from removing the mean. All three use the same static depth-energy metric. Resolve flow and depth on their own clocks. Evaluate the same mechanisms using the uncorrected NOAA historical field. Compare with the same meter bins and the earlier supports, the presence of a valid depth and the control errors split by early, late, flood, ebb and reversal.

A plausible next-stage candidate must be better than linear at both northern stations overall and in each time half, be no more than 5% worse at either Oakland site and have the same direction of change at both quadrature resolutions. Apply the previous 1e−9 m²/s side-normal and 1e−8 m³/s storage thresholds and reject numerical or source failures. Also report independent paired daily block intervals and speed changes. No coefficient or mixture chosen after the comparison. No change to the live field.

## Measured

Paired vector error at the default sensor bin in cm/s.

Matched two-hour support, timing of reversals and independent flux checks along every side.

## Results

Both quadrature runs reproduced the original controls and all fixed-vertex results at each measured time split. A synthetic ramp and a constant input verified the causal 25-hour average. The largest additional water imbalance per cell was below 2.82 × 10⁻¹³ m³/s.

Restricting the response to the tide changed Martinez error from 28.33 to 24.69 cm/s, but Southampton rose from 14.23 to 16.44. The slower component alone produced 28.31 and 14.32. The split points to the tidal part of the correction as the larger source of the difference at both sites.

Penalizing shear gave 27.12 cm/s at Martinez and 14.76 at Southampton. The latter improved on flood from 13.09 to 12.53 and worsened on ebb from 15.40 to 16.85. With the same method applied to the raw historical source the respective all-time errors were 26.48 and 13.56.

At Oakland Outer the slow-component trial reduced overall error from 18.99 to 18.76 cm/s. At Oakland Inner the tide-only trial reduced error from 12.78 to 12.16. These are different rules and cannot be combined into a single winning comparison.

## Physics

The depth correction is strongest in alternating flow. Reducing the shear softens its gains and its losses. The depth-integrated constraint by itself does not specify the current at a meter height.

## Prediction

All three candidates failed the two northern station gate. The paired measurement counts and the signs of change remained consistent between the two quadratures.

## Decision

Reject all three as operational changes. Test the vertical distribution of the repair to freshwater transport separately from unresolved bed relief.

## Limitations

Prior outcomes on the same sites informed this experiment. This is a diagnostic comparison of archived velocities, not new forecast evidence.

A time average can include meteorological changes, and neither a residual nor a tidal component uniquely isolates a physical force.

## Reproduction

Run phase.py LAYERS_CACHE PRIVATE_FILE NEW_JSON following bay-fan-exchange. Use the same extract.py file output, environment, survey tiles and velocity archives. The test stops if a time interval, meter sample count or original result differs.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Both spatial resolutions completed on the historical controls. No later forecast entered this test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-fan-shear-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-fan-shear-20261231.json)
