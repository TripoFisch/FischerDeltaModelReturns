# Does the equal physical estimate survive delayed and missing sensors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-physicalclock-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The equal solar and tide estimate survived every single-donor removal at the ten added sites. The delayed and earlier gauge tests left uncertainty.

## Question

Does it still improve temperature forecasts when every upstream thermal donor is removed one by one?

## Method

The simple equal average of the motion-sensitive and motion-free thermal responses performed well on fresh estimates. Its sensitivity to delayed thermal inputs and specific donor stations still needs to be measured.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

With fresh readings, nine of the ten added gauges and five of seven launches beat both holding and water. The rolling error of 0.7227°C fell to 0.7036°C. The launch-resampled range for the change was −0.0284 to −0.0090°C. All five consistently reporting newer gauges improved against both basic references.

At the earlier six, the estimate reached 0.5282°C but the difference from rolling spanned −0.0096 to +0.0036°C. On four-hour lags the ten still averaged 0.7297°C against 0.7419°C. Their resampled range included a loss.

New sites were mixed. Bacon Island reached 0.501°C, First Mallard 0.757°C and Second Mallard 0.794°C. Nearby northern stations gave 0.683°C and 0.841°C on one start each.

## Physics

Averaging varying current exposure with a sheltered estimate is a portable way of acknowledging that a sensor may not sit in a reach-average current. It does not change the heat content of the simulated water.

## Prediction

The original seven launches were used to develop these methods. A positive subgroup result cannot establish independent skill or justify selecting a rule by station identity.

## Decision

Retain the equal physical response as an offline candidate. Check calibration and package a portable, clock-checked reproduction. Do not replace the operational method.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_physicalclock.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:15:28.845320+00:00.
- 2026-12-30 · Retain the equal physical response as an offline candidate. Check calibration and package a portable, clock-checked reproduction. Do not replace the operational method. Recorded at 2026-12-30T18:23:06.948340+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-physicalclock-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-physicalclock-20261230.json)
