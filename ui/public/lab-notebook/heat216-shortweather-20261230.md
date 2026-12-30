# How much does extended weather contribute to local water forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-shortweather-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Longer wind and air forecasts sometimes help in week two. The full archive beat seven-day repetition and holding on only three of seven starts at additional gauges and two starts at the original six.

## Question

Does extending weather support beyond a week lower second-week channel error compared with repeating the last complete weather day, and does either beat holding?

## Method

Temperatures in the Delta may respond to regional winds and air changes several days later. The hydrological model can forecast farther than a meteorological feed and may then repeat a day. A fair weather comparison must integrate the changed forcing into water and drainage instead of replacing already computed temperatures.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

Thirty-five full water temperature simulations included seven byte-identical controls. Every proposed truncation preserved preceding temperatures. A change to the hidden weather suffix left the truncated forcing unchanged. Maximum relative heat-budget error was below 3.7 parts per billion.

At the additional gauges, 9,032 second-week readings gave 1.013°C with all available weather and 1.053°C with a seven-day cutoff. Three and ten days gave 1.238°C and 0.982°C. Repeating the previous week's daily cycle gave 0.958°C. Holding gave 1.130°C.

At the previous six gauges, 24,677 second-week readings gave 0.837°C with full weather, 0.882°C after seven days, 1.085°C after three, 0.823°C after ten, 0.842°C on the prior cycle and 0.965°C holding.

## Physics

The timing of an air or wind change matters because channels absorb and release heat over days. Changing the forcing also changes modeled drainage water, so each case used the full solver rather than replacing temperature output.

## Prediction

These replays cannot identify a universally superior forecast duration. The label observed in the receipts means an earlier seven-day weather cycle. No future observed weather drove the simulations.

## Decision

Reject a blanket rule that the longest available weather always wins and keep the full weather control. Test daily means separately from intraday timing.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Only the air and wind forecasts are truncated. The previous weekly cloud and dew-point cycles remain in use with dew point limited by air temperature.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_shortweather.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:02:44.515783+00:00.
- 2026-12-30 · Reject a blanket rule that the longest available weather always wins and keep the full weather control. Test daily means separately from intraday timing. Recorded at 2026-12-30T17:22:14.289134+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-shortweather-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-shortweather-20261230.json)
