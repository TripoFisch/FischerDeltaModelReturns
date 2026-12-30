# Does smoothing the switch to forecast weather improve water temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-join-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Removing the air-temperature adjustment helped three western stations and hurt the three eastern stations. Removing the wind adjustment helped the mean slightly, while the Rio Vista difference persisted.

## Question

Is the transition from an observed temperature to the first weather forecast holding back the water calculation?

## Method

Remove the air and wind adjustments separately and together, then repeat the air change with drainage unchanged. Keep all water, heat and clock controls.

## Measured

Heat budgets and paired Delta thermometer errors by day, start and station.

## Results

The 35 heat calculations preserved the entire warmup and reproduced all seven weather controls. Relative heat imbalance stayed below four parts per billion.

On 50,954 readings, the earlier L weather scored 0.8696 °C. Removing the air correction scored 0.8724. The same surface change without adjusting the drainage input scored 0.8721. Removing wind adjustment alone scored 0.8668, and removing both scored 0.8694 °C.

On day one, removing air adjustment increased error from 0.8716 to 0.8772 °C. Removing only the wind adjustment reduced it to 0.8644 and helped in five of seven complete replays. Even with a date omitted its overall advantage stayed positive.

Removing the air adjustment lowered errors at Mallard Island, Rio Vista and Beldon Landing but raised Old River at Highway 4 from 0.897 to 0.924 °C. At Rio Vista on September 18 the air and wind alternatives scored 0.503 and 0.513 against 0.221 °C for fallback.

On 50,345 common observations, holding scored 0.8469 °C and even the wind-only alternative averaged 0.8685 °C.

## Physics

The change reaches water through the surface budget and the trailing-day air proxy for drainage. The surface-only and combined air experiments produced very similar errors.

## Prediction

The small wind gain did not resolve the western station loss. No alternative passed the controls against both L and fallback.

## Decision

Retain the earlier weather behavior. Check whether the forecast adjustment uses air valid at the same time as the measurement.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The single-cycle weather field is common to the entire network. The earlier travel-based initialization and subsequent corrections at gauges were deliberately excluded.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Retain the earlier weather behavior. Check whether the forecast adjustment uses air valid at the same time as the measurement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-join-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-join-20261230.json)
