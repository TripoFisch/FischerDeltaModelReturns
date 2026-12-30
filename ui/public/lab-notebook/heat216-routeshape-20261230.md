# Can air alternatives share a slow trend without damaging changes within a day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-routeshape-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Separating the fast and slow responses of the two air forecasts made less than a thousandth of a degree of difference to average temperature error.

## Question

If a stronger level forecast misses daily changes, should the thermal response follow a different time scale?

## Method

The physical ensemble had a lower temperature error, but at ten gauges the daily changes raised concerns. The regional air retains actual multiday forecast swings while the daily-increment driver can lose them. Separate slow regional variability from faster departures without using any later measured data.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

With fresh temperatures, replacing the faster departures by the regional forecast gave 0.5065 and 0.6741°C, versus 0.5066 and 0.6740°C for the original pair. The daily-change member gave 0.5067 and 0.6742°C.

Extending the slow averaging window to 49 hours gave 0.5064 and 0.6741°C. With four hours of reporting delay it reached 0.5300 and 0.6986°C, close to 0.5303 and 0.6986°C for the unchanged pair.

## Physics

The two forecasts shared thermal storage and near-identical high-frequency responses. Shifting the source of the fast departures had little effect on station-level error. This test changed only the predicted reading.

## Prediction

None of the three variants reliably lowered both errors for the level and its daily changes. Launch uncertainty and omission checks ruled out promotion under the study plan.

## Decision

Reject the decomposition. A new atmospheric event is more informative than choosing between nearly identical response curves.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_routeshape.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:27:35.596300+00:00.
- 2026-12-30 · Reject the decomposition. A new atmospheric event is more informative than choosing between nearly identical response curves. Recorded at 2026-12-30T18:30:55.144660+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-routeshape-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-routeshape-20261230.json)
