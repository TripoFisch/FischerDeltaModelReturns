# How long does a day's heat stay near the thermometer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-heatdelay-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The lagged solar signal helped when the water was allowed to retain heat locally. Flushing it completely through each reach hurt.

## Question

Could physical storage of the local surface heat cycle improve the swings that remain after the slow rolling estimate?

## Method

A bank-level sensor may respond to surface heating with a lag that depends on depth, flow and exchange across the reach. A fixed daily sinusoid cannot represent a specific incoming cloudy day. Use the simulated volume, depth and water speed as geometry. Keep the pre-issue local temperature history as the only fitted input.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

Allowing flow and a one-day exchange time raised error to 0.543°C at the earlier six and 0.748°C at ten other sites. Flow alone also worsened both groups.

The thermal column without flow reduced errors to 0.528°C and 0.720°C from 0.531°C and 0.723°C. At Bacon Island it reduced 0.503°C to 0.498°C. One unflushed response failed the nonnegative heat condition and kept the prior estimate.

## Physics

A reach may receive water with the same solar history as its surroundings. Washing away every local temperature anomaly as soon as water traverses a short channel can exaggerate heat loss.

## Prediction

A local solar signal helped slightly. Gains reversed in an omission check at the ten thermometers, which still scored four joint wins out of seven.

## Decision

Reject the reach-length flushing rule. Check the unflushed solar signal jointly with simulated tidal motion.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_heatdelay.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:58:34.094233+00:00.
- 2026-12-30 · Reject the reach-length flushing rule. Check the unflushed solar signal jointly with simulated tidal motion. Recorded at 2026-12-30T18:05:03.618475+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-heatdelay-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-heatdelay-20261230.json)
