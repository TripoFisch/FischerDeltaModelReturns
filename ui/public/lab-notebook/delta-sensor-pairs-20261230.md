# How can the next Delta run preserve a fair point comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sensor-pairs-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The model can now keep an estimated sediment concentration at each gauge alongside the channel mean without changing the water or sediment simulation.

## Question

Can the solver retain channel averages and the estimated sediment at each instrument without changing predictions used for the existing score?

## Method

Write a separate experimental sediment series inside the local solver output. Preserve all ordinary water-quality fields, issue times and existing ledger series.

## Measured

Compare paired output against the independently recomputed values in all three available replays. Require exact channel identity, no invented series for invalid stations, correct publication time alignment, no changes to reference score history and a tested legacy path.

## Results

For October 18, November 2 and November 19, compare five point estimates per timestamp against an independent interpolation through the solved channel cells. The 30,255 model samples agreed to within 3.6 times ten to the minus fifteen mg/L.

The channel and storage arrays remained identical in all three replays. A test crossing midnight checked that the exported point and mean use the same issue time, first timestamp, quarter-hour spacing and partial-day bounds.

## Physics

The extra calculation only reads the current concentration field. It converts the configured distance from feet to metres and interpolates at cell centres, holding the closest centre out to either end.

## Prediction

Agreement here verifies extraction and timing. The 30,255 checks compare two calculations on the same model water. They are separate from measurements.

## Decision

Keep paired values as an optional private diagnostic. Leave the map, ledger and headline comparison on the original channel mean.

## Limitations

The instrument measures turbidity. Field validation still requires independent suspended sediment concentrations and representative sampling depths.

Retrospective hydraulic inputs and later measurement retrievals limit this to development testing. No reserved forecast period was opened.

## Reproduction

Start with the development bundle and the separate verification archive. The attached replay instructions specify the commands, origin times, filters and summary files.

## Record history

- 2026-12-30 · Registered before candidate evaluation.
- 2026-12-30 · Completed the registered comparison and recorded the results. Keep paired values as an optional private diagnostic. Leave the map, ledger and headline comparison on the original channel mean.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sensor-pairs-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sensor-pairs-20261230.json)
