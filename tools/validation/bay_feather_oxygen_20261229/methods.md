# Forecast protocol and result guide

## Support

Read the 2024 and 2026 [CDEC event files](../bay_feather_outlets_20261229/methods.md) using exact hourly pairs. Oxygen uses mg/L and temperature °C. Preserve raw zeros, missing codes and flags separately. The broad validity range is 0–30 mg/L. Neither season had a numerical rejection in that range check. Measure a possible isolated spike as more than 1 mg/L away from the mean of two adjacent hours that differ by less than 0.25 mg/L. These are diagnostics only.

Require 48 complete preceding hours through 08 UTC at both stations. The 2024 issue dates are July 4–17. The later season has 16 eligible spring issues and 17 in July. Daily error is the mean signed error over at least 18 paired hours before scoring absolute and squared error. Hourly errors retain each valid pair. Duration and six-hour checks require a complete unflagged target day. The longest run requires a complete 336-hour sequence. Never bridge a missing value with a prediction. Repeated target dates occur at multiple forecast leads. The warnings table also counts distinct days with verified six-hour events and days with any advance detection.

CDEC standard-time labels are converted to UTC with an eight-hour offset. The alternative civil clock and one-hour cutoff checks withhold the final reading and advance for an extra hour before scoring. Post-launch input deletion uses every original date, even dates excluded for insufficient history. No 2025 measurements enter. The GEFS 2 m air forecasts were issued 20 hours before launch. [Weather checks](../bay_thermal_source_20261229/forcing_source.py) enforce issue and modification cutoffs. These steps do not reproduce the actual publication time of gauge observations.

## Chemistry and flow

The [oxygen column](../../../crates/fdmr-math/src/biology.rs) uses the [freshwater saturation and reaeration functions](../../../crates/fdmr-math/src/fate.rs). The temperature formula agrees with the [USGS solubility reference](https://water.usgs.gov/water-resources/memos/documents/WQ.2011.03.pdf#page=6). The experiment uses the native Python binding, with a separate mathematical check at five temperatures, four initial concentrations, three flow conditions and two demands. For each hour it moves concentration exponentially toward saturation less the demand divided by the reaeration rate. The rate per day at 20°C is 3.93 times the square root of speed divided by depth to the power 1.5. Temperature scaling uses 1.024 per °C.

|Scenario|Speed, m/s|Depth, m|Demand, mg/L per day|
|---|---:|---:|---:|
|Slow|0.03|15|0 or 0.1|
|Middle|0.10|8|0 or 0.1|
|Fast|0.25|3|0 or 0.1|

These are sensitivity tests. They are not observed vertical profiles, surveys or calibrated biological rates. Pressure scenarios scale effective saturation by 0.97 or 1.03 while preserving concentration and sink dimensions. They do not estimate actual weather pressure. Water and oxygen perturbations move only the earlier readings. A separate perfect-temperature diagnostic keeps the original oxygen history and requires complete future temperature at both stations.

## Other methods

Repeat the last hour, last day mean or last daily cycle. The alternative weather trajectories filter forecast air changes over 4 or 10 days and pass a fifth of that change to the water. The paired trajectory gradually shares the thermal cycle while preserving the local mean. The 2024 minimum daily error selected simple cycle repetition. Its advantage over the daily mean was about 0.00001°C and should be regarded as negligible.

Oxygen departure means observed concentration minus the sea-level freshwater equilibrium estimate at local temperature. Level holds the last departure and adds it to projected saturation. Phase repeats the latest 24 departures. Exchange decays them over three days. Common relaxes each station's average departure toward the two-site mean while retaining its daily cycle. Momentum adds a damped shared tendency from the preceding two days. When the projected temperature repeats exactly, repeating its oxygen departure reproduces the original oxygen cycle. These equal predictions are controls and cannot independently confirm each other.

The pulse models apply changes in upstream departure relative to its own delayed launch reference. For later hours, when upstream readings are unavailable, the past daily cycle is repeated. The WQ5 forecast is unchanged between these pulse trials. Each distance and speed gives one fixed delay or a weighted 0.8, 1.0 and 1.2 multiple of that delay, rounded to whole hours with weights 0.25, 0.5 and 0.25. The same speed at both assumed distances tests sensitivity to geometry, without identifying true velocity.

## Checks

[2024 estimated bands](historical.json) use the signed tenth and ninetieth percentiles of daily residuals at each station and lead. [2026 coverage](coverage.json) uses cells with at least eight earlier errors. The interval score is width plus ten times any distance outside the band. Lower is better. This single earlier summer and overlapping issues preclude reliable probability calibration.

The 6 mg/L concentration is an application input screen. The 8 and 9.5 mg/L levels and 90% of nominal saturation are diagnostics. For the relative measure, the daily check averages hourly departures from 90% of the corresponding equilibrium concentration. The six-hour count need not be consecutive. Stable excludes days with five or six observed hours below the screen because a single changed observation could flip their six-hour classification. Clear excludes daily averages within 0.3 mg/L of a screen. Empty classes stay unevaluated.

|Evidence|2024|2026|
|---|---|---|
|Initial conditions and quality|[support](support-2024.json)|[support](support-2026.json)|
|Station timing|[lags](lags-2024.json)|[lags](lags-2026.json)|
|Temperature|[water](water-2024.json)|[water](water-2026.json)|
|Concentration|[oxygen](oxygen-2024.json)|[oxygen](oxygen-2026.json)|
|Activity screens and durations|[warnings](warning-2024.json)|[warnings](warning-2026.json)|
|July starts|[July](july-2024.json)|[July](july-2026.json)|
|Sensor and cutoff tests|[sensitivity](stress-2024.json)|[sensitivity](stress-2026.json)|
|Known future temperatures|[diagnostic](replacement-2024.json)|[diagnostic](replacement-2026.json)|
|Unmet criteria|[decision](decision-2024.json)|[decision](decision-2026.json)|
