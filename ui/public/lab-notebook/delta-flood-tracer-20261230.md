# Does salt appear or disappear at a drying shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-tracer-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A dry cell receiving one cubic metre of tracer initially lost half its mass. Removing the fictitious water and solving short bank withdrawals together closed all 85 controlled cases.

## Question

Does salt appear or disappear at a drying shoreline?

## Method

Track real dissolved gradients through small wetting and draining cells and native river replays. Test a smaller volume floor and a conservative coupled bank solve.

## Measured

Check inventory, extreme concentrations, uniform tracers and particle crossings separately.

## Results

The old method exceeded the mass tolerance in 36 of 85 small tests. Making the old cushion much smaller left seven failures and caused extreme concentration spikes. The new method closed all 85 to within two quadrillionths of a mass unit.

Ten of 16 double-precision river tests with a concentration gradient missed the relative tolerance. None did after the change. The largest relative error fell from 0.0000193 to below 0.000000000000014. Deep-water controls agreed within rounding.

In 48 separate releases the particle engine kept total mass intact. Particles entered the basin in 30 and the count later fell in 24. No banked case showed a crossing from this release.

All 544 tests passed in the broader run, including eight new shoreline and flow-history checks.

## Physics

The starting water sets the available inventory. If a bank returns more than a cell initially holds, incoming water must contribute to both the outgoing concentration and the receiving junction mixture.

## Prediction

No field accuracy claim. All tests used synthetic water and no protected dates.

## Decision

Keep the conservative flooded-cell and junction update in the local candidate. Reject a smaller artificial volume as a substitute.

## Limitations

The pulse and tracer were synthetic. This establishes a budget, not the timing of a real salt pulse. The particle test used a particular release location, clock and three seeds. The new implicit calculation can change the timing of an exchange. Some replays reached 400 transport substeps.

## Reproduction

Run the committed checks or rebuild with the current native solver and the historical Python controls as described in the guide.

## Record history

- 2026-12-30 · Registered before scoring.
- 2026-12-30 · Keep the conservative flooded-cell and junction update in the local candidate. Reject a smaller artificial volume as a substitute.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-tracer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-tracer-20261230.json)
