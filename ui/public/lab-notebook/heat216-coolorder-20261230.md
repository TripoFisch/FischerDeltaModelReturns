# Does the order of cooling days matter, or is slower relaxation enough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-coolorder-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A rolling 24-hour cooling estimate lowered the earlier six-site error to 0.531°C, but the evidence did not distinguish the sequence of cooling days from a lower average rate.

## Question

Can a constant reduction in attenuation explain the apparent gain from cooling days alone?

## Method

Both cooling-only and warming-only transfer had some benefit, so a reduced rate alone could look like physical evidence. A reversal or phase shift of the same cooling exposure preserves total attenuation while acting at different points in the forecast. An alternative one-day moving mean avoids switching at arbitrary daily boundaries.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

For the additional gauges the daily cooling rule gave 0.729°C. Equal total exposure spread at a constant fraction gave 0.741°C and the uniform half rate gave 0.744°C. Reversing the sequence gave 0.762°C and shifting exposure by seven days gave 0.752°C.

On the original sites those five estimates gave 0.537, 0.540, 0.555, 0.552 and 0.546°C respectively. The constant, reversed and shifted controls ended with the same cumulative attenuation within 1e-11.

At additional sites the central 95% launch-resampled range for daily minus matched constant error ran from −0.030 to +0.005°C. At earlier sites it ran from −0.018 to +0.013°C. Both span zero.

The rolling heat window gave 0.723°C and 0.531°C with fresh data and 0.742°C and 0.539°C with four hours delayed. It won only four starts against fresh water and holding in the additional group.

## Physics

Cooling days outperformed the opposite warming days on average. Controls with identical end-of-forecast attenuation were too close to establish a specific mixing sequence. A rolling exchange estimate changes less abruptly at the end of each day.

## Prediction

The rolling rule was a sensitivity test on the same seven launches. The numerical gain is descriptive.

## Decision

Do not attribute the improvement solely to the order of mixing events. Carry the trailing estimate into donor and clock checks as a selected research variant.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The first predicted 24-hour mean applies throughout day one. This uses only forecasts available to the historical calculation.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_coolorder.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:26:12.182617+00:00.
- 2026-12-30 · Do not attribute the improvement solely to the order of mixing events. Carry the trailing estimate into donor and clock checks as a selected research variant. Recorded at 2026-12-30T17:29:25.955592+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-coolorder-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-coolorder-20261230.json)
