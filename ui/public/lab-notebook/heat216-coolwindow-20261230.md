# Does replacing day boundaries with a trailing thermal window improve point forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-coolwindow-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The 24-hour cooling window retained its 0.531°C error on the original six and kept a small mean gain under every single-donor omission. The improvement over the previous estimate remains uncertain.

## Question

When the air heats one afternoon and cools during the next night, can accumulated heat over 24 hours preserve the benefit without depending on a chosen day boundary?

## Method

A moving 24-hour heat integral follows the transition between heating and cooling more continuously. It is a sensitivity analysis. These seven launches have already been used to inspect this approach, so it is not independent confirmation.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

The original six had 0.531°C RMSE against their 0.542°C point comparison, 0.816°C for simulated channels and 0.847°C holding. The first day gave 0.214°C, days two through seven 0.437°C and the second week 0.603°C.

Removing any one donor left the earlier-site error 0.003 to 0.016°C lower than the earlier method. The whole-launch interval for the original difference ranged from −0.052 to +0.034°C. Six of seven dates beat the channel and holding, but only four beat the previous local point mean.

The ten additional gauges gave 0.723°C, against 0.789°C for the prior transfer, 0.979°C for the channel and 0.983°C holding. First-day error was 0.320°C and second-week error 0.856°C. The mean gain over the prior method survived every single missing donor, but only four of seven dates beat channel and holding together.

With all recent measurements delayed four hours, errors were 0.539°C at the earlier gauges and 0.742°C at the additional gauges. One missing donor could now reverse the earlier-site advantage.

## Physics

A trailing heat integral avoids an artificial switch at the end of an entire forecast day. It remains an approximate way of representing thermal memory at a sensor.

## Prediction

The earlier-site advantage is promising but the seven-launch uncertainty interval still includes a loss. No independent campaign was used.

## Decision

Keep this as a selected research comparison. Test whether its gain depends on complete wind and air forecasts. Do not change production temperatures.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The sensitivity was selected after examining the original seven launches, so it does not constitute independent validation. The daily0 and daily4 columns in this receipt mean the rolling variant with fresh and four-hour delayed readings.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_coolwindow.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:27:18.168991+00:00.
- 2026-12-30 · Keep this as a selected research comparison. Test whether its gain depends on complete wind and air forecasts. Do not change production temperatures. Recorded at 2026-12-30T17:31:10.788296+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-coolwindow-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-coolwindow-20261230.json)
