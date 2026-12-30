# Can simulated tidal motion predict a gauge better than a fixed lunar cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-tideflow-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Simulated changes in current and water storage improved error across the ten added gauges but missed the same three launches.

## Question

At stations along tidal reaches, does advancing and retreating water displace the assumed twelve-hour temperature oscillation?

## Method

A fixed harmonic has no knowledge of reversing flows. The same flow can bring warmer water during one part of the tide than another. Test linear sensitivity to the simulated stage and current at a fixed thermometer. A competing treatment follows the recent displacement of flowing water along its reach.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

Using water volume and speed reduced the observed-temperature error from 0.7227°C to 0.7126°C at the ten sites. At the six earlier locations the change was 0.5310°C to 0.5301°C.

All 94 site and launch combinations supported the phase fit. Short excursion and volume alone also improved average scores. Each won four launches at the ten, and each worsened at Bacon Island.

## Physics

A lunar harmonic cannot account for variable river flow through the reach. Water volume is an imperfect proxy for tidal height and the current is based on the modeled reach-average section.

## Prediction

This trial produced no robust improvement over rolling at the six original sites and missed the ten-site launch requirement.

## Decision

Keep the phase signals for a separate joint forecast experiment. Do not adopt a flow-based replacement.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_tideflow.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:58:27.154997+00:00.
- 2026-12-30 · Keep the phase signals for a separate joint forecast experiment. Do not adopt a flow-based replacement. Recorded at 2026-12-30T18:04:58.245880+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-tideflow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-tideflow-20261230.json)
