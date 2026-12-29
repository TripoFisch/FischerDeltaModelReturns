# How much of the apparent skill comes from the same lower gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-independence-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The one-way salt profile lost accuracy when the pressure came from two other gauges.

## Question

Bay Point contributes one end of the imposed gradient and one end of the measured vertical difference. Do the gains survive when the gradient comes from two other gauges?

## Method

Use the same 25-hour trailing CDEC Martinez–Mallard gradient over 30 km, excluding every local EC value from the dynamics and midpoint positivity bound. Keep the original paired timestamp masks. Compare the instantaneous local lower pressure gradient, its 25-hour mean, the independent CDEC pressure, and the local slope lagged one quarter hour with no future samples. Require the same timestamps in all arms. Do not change the pressure height or vertical mesh between them.

Use the previous twelve-cell Richardson column, 60-second steps and pressure median, coupled one-way to the signed momentum equation with only the previous step's simulated jump. Repeat the unstratified momentum calculation with the corresponding pressure slope. Compare to the original coupled two-layer local method. Alongside RMS report temporal correlation against the measured salt difference and its error after removing each half's mean. Compare to zero difference and to the first fortnight mean carried into the second as simple diagnostic controls.

Use the same observed-mean, earlier checksums and masks. Exclude any CM31 upper assignment. Report first and second half station support and adverse transfer. Preserve the original controls and all weak periods.

## Measured

A reduction in salt RMS against zero alone is insufficient to establish front timing. Require savings against the first-half mean control and a positive centered comparison independent of the local height pair. Document whenever the result depends on an end sensor or the forecast horizon is undefined.

## Results

Bay Point vertical error rose from 2,262 to 2,435 µS/cm with Martinez–Mallard pressure. Velocity error rose from 5.04 to 5.39 cm/s.

The first-fortnight mean beat both profiles in all three second halves. Correlations with the remote gradient ranged from 0.025 to 0.207. Local correlations were 0.241–0.388.

## Physics

The distant gauges sample a different reach. The test removes reuse of the local lower reading but also changes the physical forcing scale.

## Prediction

Some velocity improvement survives. The previous measured mean remains the stronger salt benchmark.

## Decision

Keep the remote-pressure and prior-mean controls in the final two-way test.

## Limitations

The sites still share a waterway. The independent pair controls gauge reuse but samples a longer reach and changes spatial and temporal support. This remains a historical mechanism check.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the remote-pressure and prior-mean controls in the final two-way test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-independence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-independence-20261229.json)
