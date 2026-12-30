# Does the next week of weather help through its daily mean or its daily swings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-synoptic-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Restoring the local daily cycle while preserving forecast daily means had little effect. At the additional thermometers, preserving forecast swings around a prior mean reduced week-two error from 1.013°C to 1.000°C.

## Question

Can a forecast of the next week's average air temperature and wind help Delta water even if its hour-by-hour pattern is less dependable?

## Method

Surface heat exchange depends both on daily mean air and on its timing. A previous week of hourly conditions may preserve a local afternoon breeze or marine cooling that a coarse forecast misses. A wet channel mixes that energy over several days.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

Replayed three weather alternatives from each of seven starts. All were identical to the full forecast through hour 168. Relative heat closure stayed below 3.7 parts per billion.

At the ten additional gauges, week-two error was 1.011°C when forecast daily means were combined with local hourly patterns, 1.000°C when the roles were reversed and 1.005°C with flat forecast days. The full weather run gave 1.013°C. A previous-week weather cycle alone gave 0.958°C and holding gave 1.130°C.

At the earlier six, the same trials gave 0.836°C, 0.847°C and 0.834°C versus 0.837°C full weather, 0.842°C prior cycle and 0.965°C holding. No alternative beat all four controls together on any launch in either group.

## Physics

Daily air means and the timing of the wind carry different heat information. Swapping only one component changed the sign of the effect across groups. Cloud, humidity treatment and fixed water conditions limit the conclusion.

## Prediction

The largest average gain over full weather at extra sites was only about 0.012°C and changed sign at the original gauges.

## Decision

Reject a general replacement of forecast daily means or hourly patterns. Retain both in the reference solver.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The final day is truncated to common input support. For changed weather here, supported_s identifies the unchanged seven-day prefix. It does not restrict the later meteorological data used in constructing each daily mean.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_synoptic.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:13:51.298390+00:00.
- 2026-12-30 · Reject a general replacement of forecast daily means or hourly patterns. Retain both in the reference solver. Recorded at 2026-12-30T17:22:40.945933+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-synoptic-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-synoptic-20261230.json)
