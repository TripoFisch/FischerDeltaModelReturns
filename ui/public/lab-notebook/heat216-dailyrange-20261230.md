# Separating daily and tidal water temperature swings from shared weather

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-dailyrange-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Using local daily and tidal swings lowered additional-site error to 0.769°C. With fresh observations it beat both holding and modeled water at nine of ten sites but only four of seven starts.

## Question

Can the target thermometer's own daily and lunar tidal cycle predict rapid swings better than the channel average, even if that sensor arrives four hours late?

## Method

A point sensor may see the afternoon sun or returning tidal water in a way that a volume-weighted channel cannot. Slow weather changes are coherent across gauges. Fitting only recent, clock-fixed harmonics separates this local cycle from a shared slow adjustment without fitting to any forecast verification.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

Every one of the 79 matched station and launch pairs had enough pre-issue temperature observations for the harmonic fit. The local fit used no verification temperatures. Changing deliberately hidden readings did not affect predictions.

With fresh readings, a shared slow change and local channel swings gave 0.779°C at the additional sites. Both measured cycles gave 0.769°C against holding at 0.983°C and unadjusted water at 0.979°C. Daily-only and tidal-only alternatives gave 0.781°C and 0.782°C. Scaling for estimated sunlight changed the combined result by less than 0.001°C.

With four hours of reporting delay the two-cycle estimate gave 0.792°C against 1.078°C holding that same delayed reading. The corresponding comparison cleared five starts, unlike the fresh test. Daily alone gave 0.789°C and tidal alone gave 0.815°C.

At the original gauges the fresh two-cycle estimate gave 0.576°C compared with 0.542°C in the earlier original-site point calculation. It cannot replace that calculation.

## Physics

Daily heating and motions near the main lunar tide can reach a point thermometer at a different phase than a volume-weighted channel. A seven-day fit can describe the local pattern without proving a tidal or radiative cause.

## Prediction

The delayed comparison cleared its own guard, but the fresh primary comparison fell short. A later cutoff changes the reference as well as the forecast.

## Decision

Keep the combined cycle for research. Check whether its delayed result holds up with independent thermometer clocks, fresh holding and omitted donors.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The archive does not establish when the reading reached a forecast server. Solar scaling uses modeled light under a repeated pre-issue cloud pattern.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_dailyrange.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:16:01.248335+00:00.
- 2026-12-30 · Keep the combined cycle for research. Check whether its delayed result holds up with independent thermometer clocks, fresh holding and omitted donors. Recorded at 2026-12-30T17:23:27.014912+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-dailyrange-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-dailyrange-20261230.json)
