# Does longer weather improve the 14-day water forecast?

**Yes on average for the dates tested.** In summer and autumn it helped both the daily averages and the daily highs and lows. In an earlier spring test it improved average errors in both areas and slightly worsened river error on day fourteen. We have kept both methods available locally. There is no automatic operational change.

## Against thermometers in July through November

All numbers are daily water temperature RMSE in °C, weighted by the number of paired station-days. A forecast day needs at least eighteen paired hours. The 426 daily starts share observations. One large weather event can affect many forecasts. The Day 14 column in a weather series is still calculated from the original issue. No subsequent observed air temperatures are fed back.

Hold keeps the latest temperature. The seasonal method blends recent water, sunlight, tidal cycles and a multiyear normal. Both weather methods use the archived GEFS control issued 20 hours earlier. They have identical forecasts for the first five days. **Short** stops adding air forcing then and retains some heat. **Extended** adds departures from normal through day fourteen, using the trailing three-day mean from day six. The effect of weather diminishes with forecast lead.

Area | Window | Station-days | Hold | Seasonal | Short | Extended | Discounted alternative
---|---|---:|---:|---:|---:|---:|---:
Rivers | All days | 33,471 | 1.4044 | 1.0278 | 0.9715 | 0.9529 | 0.9610
Rivers | Week 2 | 16,675 | 1.7082 | 1.1854 | 1.1443 | 1.1171 | 1.1294
Rivers | Day 14 | 2,376 | 1.9462 | 1.2360 | 1.2075 | 1.1958 | 1.2014
Interior | All days | 33,201 | 1.2024 | 0.9043 | 0.8470 | 0.8213 | 0.8336
Interior | Week 2 | 16,561 | 1.5055 | 1.0782 | 1.0316 | 0.9934 | 1.0123
Interior | Day 14 | 2,362 | 1.7506 | 1.1453 | 1.1136 | 1.0853 | 1.1025

## An earlier season

We chose the three-day mean before loading earlier weather. The 22 daily starts from May 26 through June 16 in 2026 have no targets in common with the July forecasts. They cover one short weather sequence. The discounted result below was examined after the spring result was known.

Area | Window | Station-days | Hold | Seasonal | Short | Extended | Discounted alternative
---|---|---:|---:|---:|---:|---:|---:
Rivers | All days | 1,710 | 1.4871 | 1.0902 | 1.0625 | 1.0518 | 1.0537
Rivers | Week 2 | 836 | 1.7628 | 1.2596 | 1.2384 | 1.2228 | 1.2266
Rivers | Day 14 | 122 | 1.8810 | 1.3268 | 1.3075 | 1.3114 | 1.3061
Interior | All days | 1,698 | 1.2636 | 0.9817 | 0.9591 | 0.9418 | 0.9469
Interior | Week 2 | 828 | 1.5551 | 1.1726 | 1.1575 | 1.1321 | 1.1409
Interior | Day 14 | 119 | 1.7612 | 1.3283 | 1.3073 | 1.3028 | 1.3030

The extended method also increased the 90th percentile of absolute river error from 1.7537 to 1.7603°C. This fails the [spring test](delta-air-spring-plan.md). The [follow-up](spring-alternatives.json) tried the other four alternatives on those same dates. Only discounting cleared both areas. Leaving out one start at a time, discounting passed the river checks against Short in 21 of 22 cases and smoothing passed in 2. These checks share targets. They do not give 22 independent confirmations.

Discounting multiplies the daily departure of forecast air temperature from its seasonal norm by 0.7679 once for each day beyond five. This is the lag-one correlation of earlier air departures, estimated in 2021 and 2022. It measures persistence of the air signal, not the skill of a weather forecast. The [follow-up spring tests](may.md) evaluated 2023 and 2024. The discounted method lost to seasonal on day 14 in 2023.

## Safeguards and limits

The [optional implementation](../notebook_source_snapshots/7b54fa07731ad2cc/weather_memory.py.txt) matched the reconstruction over 1,626,576 forecast hours within 6e-13°C. The first five days stayed identical. With the starting water readings raised by 0.3°C, 2026 river error on day fourteen rose slightly against Short. Shifting a reading is a sensitivity check. It does not establish the instrument's true accuracy.

The [12 summer and autumn uncertainty checks](full-thermal.json) improved width and interval score. Coverage of the nominal 80% range was 75.23 to 84.49%. These results are pooled across sites. Only 29 of 48 thermal indicator comparisons protected both misses and false alarms, or 40 after excluding readings within half a degree of a threshold. The unfiltered result governs. Keep fish warnings unchanged.

See the [weather source and lead times](weather-leads.md), [daily errors](weather-fortnight.json), [frozen spring choice](spring-choice.json) and [spring errors](spring-thermal.json). The [earlier report](weather.md), [uncertainty analysis](weather-risk.md) and [weekly exposure](weeks.md) concern the shorter method. Archive issue times are available for [NOAA GEFS](https://registry.opendata.aws/noaa-gefs/). Water gauge receipt times are missing. These are retrospective tests by measurement time, with no matched outside temperature forecast.
