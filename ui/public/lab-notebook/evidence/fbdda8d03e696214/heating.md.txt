# Do issued weather changes help after accounting for the river's stored heat?

27 December 2026 UTC at `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`. The
[water-only trial](memory.md) improved week two on average but hurt
July–September, and missed some first-week temperature bands. Those
results are known. The [weather check](weather.md) verified 25 on-time
GEFS runs. Freeze this diagnostic before calculating the effect of
the new input. Use these same historical water starts, both delays
and all measured days. No assessment of new issued Sturgeon forecasts.

Hold the last reading, calendar and original fixed-memory predictions
unchanged. Recheck them against the saved [water replay](memory.json).
Use only the earlier GEFS control 2 m air temperatures and Franklin
3 NW daily normals in the [weather archive](air.json). Linearly
interpolate forecast air temperatures from six hours before start
through the end of day 14. At each one-hour midpoint subtract the
normal for local standard time (UTC minus six hours). Use no actual
target weather. The file and all interpolated values must already
exist by each start.

## Heat budget

Derive an effective water depth once from the first model section
of mc-to-bay at Morgan City. Integrate linearly interpolated section
width from bed to local zero elevation, then divide area by the top
width there. This is an assumed well-mixed depth and reference level.
Use the [earlier Longview test](../longview_weather_20261227/heating.md)
coefficients of 20 W/m² per °C of air–water difference and 4.186 MJ/m³
per °C. The new departure from seasonal water temperature relaxes to
the forecast air departure with time constant equal to volumetric
heat capacity times depth divided by exchange coefficient.

Start from the same 72-hour water departure at issue. At each hour
integrate exactly assuming the midpoint air departure stays constant
for the hour. Average the resulting water departures over each day,
then add the target seasonal water temperature. Run the same model
with air departure fixed at zero to isolate any weather contribution.
This is a test at one thermometer. It omits movement of heated water,
vertical mixing and the effects of actual water depth and sunlight.

## Decisions

Give daily errors, mean bias, 10th and 90th percentiles, spread by
start, incorrect red drum temperature categories, dates and quarterly
results using the same definitions as the memory study. Compare the
weather calculation with holding, seasonal mean, fixed memory and
its own zero-air-departure control over days 1–3, 4–7 and 8–14.
Require 5% lower RMSE than every control in all three bands for both
delays, no individual day or quarter-band over 5% worse than holding
or fixed memory and strictly smaller week-two error width than both.
Require no more wrong temperature classes in any band than either
holding or fixed memory. Also report the weather contribution against
its direct twin by quarter and band. Count a contribution as consistent
only if it reduces RMSE in at least two quarters in each band and
delay. Report failed conditions and stop. No parameter selection.
No competitor or catch forecast is verified by this test. A pass
only warrants a prospective check.
