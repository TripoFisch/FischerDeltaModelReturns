# Does a point thermometer have a lasting offset from a whole channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pointbias-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Keeping a permanent sensor offset made the forecast worse. A change in which dates failed suggested testing how surface cooling affects the estimate.

## Question

Is a local sensor offset being washed away in the calculation even when only water should be replaced?

## Method

Replacing water does not move the thermometer. A bank sensor can remain systematically different from the channel average because of depth, mixing and its daily exposure. This calls for separating the initial local offset, the periodic signal and the broader temperature change. A full water pulse and a persistent point effect represent different mechanisms.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

At additional gauges the unchanged daily-plus-tidal estimate had 0.769°C fresh error. Preserving both offset and measured cycle gave 0.867°C. Retaining just the offset gave 0.836°C. Holding was 0.983°C.

Using the measured local cycles and shared tendency alone gave 0.783°C. Using only cycles with no broader movement gave 0.968°C. No alternative cleared all safeguards. On the original gauges the four fresh errors ranged from 0.605 to 0.857°C, above 0.576°C for the paired harmonic control.

The original combination missed the paired water and holding target on 19 August and 3 and 18 September, but shared movement alone missed on 3 September and 3 and 18 October. Whole-launch resampling for shared movement alone gave a central difference from holding of about −0.390 to −0.047°C. It missed the joint target on three dates.

With a four-hour delay the shared-only error was 0.784°C compared with 0.792°C on the earlier combination. Keeping that effect through active mixing has no independent observational verification.

## Physics

A location-specific effect does not explain all channel errors. A different answer by launch cannot be assigned to instrument bias or water replacement from this limited comparison.

## Prediction

Some alternatives redistribute errors across launches. The best point estimate in fresh data still comes from the earlier two-cycle combination.

## Decision

Reject a permanent offset. Test whether net heating and cooling alter the duration of a point departure.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These are forecasts for instruments with pre-issue readings, without evidence about a gauge's lateral placement or calibration.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_pointbias.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:23:55.031324+00:00.
- 2026-12-30 · Reject a permanent offset. Test whether net heating and cooling alter the duration of a point departure. Recorded at 2026-12-30T17:25:50.526196+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pointbias-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pointbias-20261230.json)
