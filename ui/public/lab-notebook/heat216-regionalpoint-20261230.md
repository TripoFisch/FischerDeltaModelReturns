# How does regional air forcing affect the portable thermometer estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-regionalpoint-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Changing the regional air guidance improved some point forecasts, but none met all earlier criteria.

## Question

Does changing the central air trajectory improve the estimate after including the solar and tidal response, not only the channel water?

## Method

A representative air forecast can affect incoming water, the thermal memory of the receiving channel and the additional information available from existing donors. The same regional error could reappear through any of these pathways.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

The equal regional forcing cut the physical estimate from 0.5282°C to 0.5261°C at the original six and from 0.7036°C to 0.6970°C at the ten added sites. The latter beat the original water and holding on only four launches.

Keeping only the day-to-day regional air change reduced the ten-site error to 0.6844°C, beating the original channel and holding on all seven starts. It increased the six-site error to 0.5307°C and was less consistent against weather observations.

## Physics

Different air forcing changes heat in donor and receiving water, so comparing only to the original water calculation conflates the gain from forcing and the point response.

## Prediction

The strongest result in one group did not transfer universally. It needs a comparison against the channel calculation on the same atmospheric trajectory.

## Decision

Require matched-forcing water and clock comparisons before considering this result further.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_regionalpoint.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:20:25.086525+00:00.
- 2026-12-30 · Require matched-forcing water and clock comparisons before considering this result further. Recorded at 2026-12-30T18:25:59.922525+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-regionalpoint-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-regionalpoint-20261230.json)
