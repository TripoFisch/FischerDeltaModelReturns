# Can two physical temperature descriptions survive clock and sensor uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-splitlayer-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Keeping separate clocks for borrowed temperature changes and local heat loss did not give a consistent winner.

## Question

Does an equal average of the current-sensitive and volume-sensitive forecasts improve when the upper layer has its own thermal response?

## Method

The current signal can be too strong for a sensor beside the main flow. The preceding experiments suggest both a speed-sensitive and a sheltered-water component. Convective cooling can deepen the active layer even when the daytime heating signal comes from a shallow surface. Isolate whether thermal response should alter the borrowed tendency, the local cooling clock or both.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

Changing only the cooling clock reduced average error across six to 0.5265°C with fresh instruments and 0.5382°C when delayed. The earlier rolling results were 0.5310°C and 0.5390°C.

At ten sites it scored 0.7110°C and 0.7256°C. Fresh results were weaker than the simple physical average at 0.7036°C and yielded only four joint wins. Borrowed heat alone and both clocks together each failed safeguards.

## Physics

A sensor's diurnal response can differ from its coupling to the deeper channel. The physical average was competitive without interpreting a fitted daylight coefficient as depth.

## Prediction

Several average gains failed to persist across timing, late leads or blocked uncertainty checks.

## Decision

Reject changing the two decay rates on this evidence.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_splitlayer.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:11:20.079144+00:00.
- 2026-12-30 · Reject changing the two decay rates on this evidence. Recorded at 2026-12-30T18:14:52.569557+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-splitlayer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-splitlayer-20261230.json)
