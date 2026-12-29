# Can the gates, island and bending sloughs explain the same November salt errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-coupled-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Putting the bend, restored marsh and recorded gate regime together improved all 17 marsh salt records. The transfer to the western Delta was weaker, and the actual future schedule was unavailable at issue.

## Question

Do gates responding to the seasonal operation or the likely shutdown error remove the main weakness of the bend model, and does adding real tidal storage help?

## Method

Compare no change, turning losses and flooded storage under the same gate schedules. Separate known operating history, early thermal predictions, modeled shutdowns and persistence at issue. Use identical schedules by exact replay only.

## Measured

Tidal pressure and flow errors, conductivity, seven forecast bands, river safeguards and the original DSM2 and last-reading comparisons. Report November recovery support separately.

## Results

The full historical replay reduced National Steel flow RMSE from 78.52 to 46.95 m³/s, timing discrepancy from 22.33 to 15.59 minutes and marsh conductivity error from 1,402 to 1,045 µS/cm. Mean error across 233 regional station-starts fell from 433.93 to 411.15.

On the 21 historical DSM2 pairs the same trial won 15 times but averaged 865.11 µS/cm against 859.41 for DSM2 and 853.08 for our prior calculation. Mallard Island day 14 worsened 52% on November 2. Wins against holding steady fell from 96 to 94 of 231.

Retaining original gate inputs with the same bend and island brought paired mean error down to 852.37. It improved 142 of the 233 regional pairs but lost a day-14 persistence win and worsened the early salt response at Tom Paine Slough and Roaring River.

Supplemental November 19 National Steel readings gave 1,564 for the original, 1,571 with geometry only and 1,010 with the recorded gate changes also included. This independent recovery was kept out of the initial screens.

## Physics

The operation record and physical storage act together. The response across the wider estuary argues against setting gate timing solely to reduce errors at one gauge.

## Prediction

Every alternative failed at least one salt protection. The ledger is retrospective, the observed transition clock is uncertain and even earlier-input gate variants use reconstructed external boundaries.

## Decision

Retain the coupled runs as diagnostics, keep the original study decisions and reject every candidate for field use. Check exchange and supply before revisiting the actual operating schedule.

## Limitations

The 2026 transition and all six original periods are known. Some mechanisms use actual operation. The outline of the restored area remains approximate.

## Reproduction

Follow joint-guide.md. Use the signed settings and exact reuse matrix in combination-inputs.json, then run python -Bu combination_scores.py coupled. Retain the saved trajectory receipts before checking the recovered gauges.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all unique settings and exact aliases. Kept the blocked persistence and competitor checks and distinguished reported and retrospective controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-coupled-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-coupled-20261229.json)
