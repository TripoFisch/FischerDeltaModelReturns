# Does the atmosphere change the thermometer forecast through the thermal donors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-moistpoint-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Recomputing delayed heat exchange and borrowed forecast changes did not rescue the humidity modifications.

## Question

Do the humidity variants help when all six donor signals and the local thermal exchange are recalculated together?

## Method

A change in atmospheric moisture changes the temperature of water delivered to the target and the forecasts supplying the slow tendency. Retaining the former donor exchange risks mismatching air and water.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

With the original rolling correction, inland and western gauges in the original six rose from 0.531°C to 0.612°C, 0.617°C or 0.605°C depending on the humidity rule. The ten added thermometers rose from 0.723°C to 0.799°C, 0.804°C or 0.816°C.

The joint solar and tidal estimator also lost against the unchanged local moisture clock for all three variants. The apparent October gains did not transfer to the other launches.

## Physics

This experiment recomputed the donor water, air and local exchange to avoid attaching a weather change only to the receiving station. The transport tags and restart perturbations intentionally stayed fixed.

## Prediction

No adjustment to the gauge forecast tested here justified the change in atmospheric moisture.

## Decision

Keep the reference humidity guidance for these analyses and investigate water temperature memory instead.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_moistpoint.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:05:02.497228+00:00.
- 2026-12-30 · Keep the reference humidity guidance for these analyses and investigate water temperature memory instead. Recorded at 2026-12-30T18:09:15.626227+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-moistpoint-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-moistpoint-20261230.json)
