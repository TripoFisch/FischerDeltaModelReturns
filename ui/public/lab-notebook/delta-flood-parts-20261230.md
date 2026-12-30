# Does transport see every step used to solve a flood?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-parts-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The floodplain driver missed intermediate channel flows when the river solver split a step. Keeping every accepted interval closed the artificial water and salt discrepancy.

## Question

Does transport see every step used to solve a flood?

## Method

Force native river subdivisions with flooded ground and compare the channel and bank transfers with the accepted hydraulic steps.

## Measured

Check interval duration, volume change and uniform tracer against unsplit and endpoint-only controls.

## Results

Six simulations divided a total of 44 river steps. In one shallow basin the endpoint calculation missed 8,148 m³ in a single channel step. With a uniform concentration of one the tracer ranged from 0.972 to 1.025.

The largest channel discrepancy across the six simulations fell below a billionth of a cubic metre. The uniform tracer stayed at one to rounding precision. Undivided runs were identical when changing only the interval rule.

Two additional simulations hit the iteration limit at the tightest, 1 mm setting. They failed under both versions.

All 544 tests passed in the broader run, including eight new shoreline and flow-history checks.

## Physics

A mean discharge must account for each accepted part of the step. Changes of direction inside the step need not appear at its endpoints.

## Prediction

No field accuracy claim. All tests used synthetic water and no protected dates.

## Decision

Keep the interval history in the local stepped floodplain driver and reject incomplete histories. Retain the existing river and transport time weights.

## Limitations

The test forces subdivision with a limit on each change in water level during the numerical solve. It cannot measure how often these subdivisions occur in issued forecasts. Older bindings without interval records retain the earlier limitation.

## Reproduction

Run the committed checks or rebuild with the current native solver and the historical Python controls as described in the guide.

## Record history

- 2026-12-30 · Registered before scoring.
- 2026-12-30 · Keep the interval history in the local stepped floodplain driver and reject incomplete histories. Retain the existing river and transport time weights.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-parts-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-parts-20261230.json)
