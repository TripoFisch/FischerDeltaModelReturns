# Are local heating and the motion of the tide separable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-jointlag-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Estimating the response to sunlight, current and tidal height together reduced error at both groups but still missed three launches at the ten gauges.

## Question

Can a jointly fitted solar response and hydraulic signal recover temperature variations that neither isolated response could predict?

## Method

Isolated tidal volume and the unflushed solar lag each reduced some missed fluctuations. They need not be independent. Test one physical lag for sunlight plus an independent tidal response. There is no parameter fit to post-launch temperatures or the identity of a gauge.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

The primary forecast reduced 0.5310°C to 0.5279°C at the six earlier gauges and 0.7227°C to 0.7042°C at the ten others. The same additional five gauges represented on every launch improved from 0.7343°C to 0.7174°C.

Dropping speed gave five wins against water and holding at the ten added sites. On 18 September it reduced error from 0.580°C to 0.559°C against 0.569°C for holding. At the original six the no-speed variant slightly worsened the average.

Fitting sunlight and motion separately or substituting short water displacement for volume failed the complete safeguards. All 94 site and start pairs supported the joint fit.

## Physics

The observed response to incoming sunlight and changing water source is better separated in one fitted history than in two unrelated corrections. The evidence concerns the thermometer, with the heat balance unchanged.

## Prediction

The mean improved, but the uncertainty range still includes losses. The alternative reaching five launch wins did not preserve the original-site gain.

## Decision

Retain the two leading variants in offline tests of timing and missing instruments. Keep the forecast unchanged.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_jointlag.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:00:13.729507+00:00.
- 2026-12-30 · Retain the two leading variants in offline tests of timing and missing instruments. Keep the forecast unchanged. Recorded at 2026-12-30T18:05:08.339128+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-jointlag-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-jointlag-20261230.json)
