# How much of the apparent skill comes from the same lower gauge?

Bay Point contributes one end of the imposed gradient and one end of the measured vertical difference. Do the gains survive when the gradient comes from two other gauges?

## Design

Use the same 25-hour trailing CDEC Martinez–Mallard gradient over 30 km, excluding every local EC value from the dynamics and midpoint positivity bound. Keep the original paired timestamp masks. Compare the instantaneous local lower pressure gradient, its 25-hour mean, the independent CDEC pressure, and the local slope lagged one quarter hour with no future samples. Require the same timestamps in all arms. Do not change the pressure height or vertical mesh between them.

Use the previous twelve-cell Richardson column, 60-second steps and pressure median, coupled one-way to the signed momentum equation with only the previous step's simulated jump. Repeat the unstratified momentum calculation with the corresponding pressure slope. Compare to the original coupled two-layer local method. Alongside RMS report temporal correlation against the measured salt difference and its error after removing each half's mean. Compare to zero difference and to the first fortnight mean carried into the second as simple diagnostic controls.

Use the same observed-mean, earlier checksums and masks. Exclude any CM31 upper assignment. Report first and second half station support and adverse transfer. Preserve the original controls and all weak periods.

## Evidence and decision

A reduction in salt RMS against zero alone is insufficient to establish front timing. Require savings against the first-half mean control and a positive centered comparison independent of the local height pair. Document whenever the result depends on an end sensor or the forecast horizon is undefined.

## Calendar and protection

Source 419b6536f7ec3e92729cb34c844d877c11405913. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests, forecast or deployment. These are known retrospective campaigns.

## Limits

The sites still share a waterway. The independent pair controls gauge reuse but samples a longer reach and changes spatial and temporal support. This remains a historical mechanism check.
