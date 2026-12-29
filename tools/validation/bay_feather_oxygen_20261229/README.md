# Water temperature and oxygen in Thermalito Diversion Pool

**No forecast change.** At these two upstream California sensors the dissolved oxygen column needs better information about inflow and mixing. Neither the column nor the 2024 selection met the common error and alert requirements. This is a retrospective test of the actual Sturgeon column under specified input scenarios. It does not establish the accuracy of a live oxygen feed.

## What was observed?

The [station locations](geometry.md) differ physically. WQ4 plots on the diversion dam beside a canal split. WQ5 is at a bend upstream. Their air-line separation is 2.66 km. A route traced through the pool is about 4.25 km. Temperature changes at WQ5 tended to precede those at WQ4 by 6–8 hours. The oxygen timing was less stable.

Hourly oxygen ranged from 9.1 to 10.7 mg/L in the first season and 8.7 to 11.0 mg/L in the second. Neither sensor dropped below the 6 mg/L screen in the regional fall-run fishing configuration. This gives **no evidence of skill during low-oxygen events**. The longest identical WQ4 sequence lasted 45 hours in 2026. We kept those readings. A rounded reading alone cannot diagnose a sensor fault.

## How close were the estimates?

The table gives dissolved oxygen root mean square error in mg/L. We compare 14 starts in July 2024 and 33 in May–July 2026. The windows overlap and are not independent forecasts. The pooled daily results use 392 and 894 station-days, with 28 and 60 on day 14.

|Estimate|2024 daily|2026 daily|2026 hourly|2026 day 14|
|---|---:|---:|---:|---:|
|Last reading|0.163|0.137|0.157|0.194|
|Previous daily mean|0.189|0.137|0.156|0.194|
|2024 choice, fixed departure from saturation|0.162|0.191|0.254|0.229|
|Sturgeon column, slow exchange|0.194|0.189|0.203|0.295|
|Sturgeon column, middle exchange|0.313|0.388|0.395|0.621|
|Sturgeon column, fast exchange|0.626|0.892|0.894|1.133|

The small selection-year gain disappeared. In July 2026 alone the choice scored 0.157 mg/L against 0.112 for the daily mean. Earlier daily errors defined a nominal 80% historical range. On day 14 it covered only 22 of 30 observations at WQ4 and 19 of 30 at WQ5. No matched issued competing oxygen forecast was identified.

A 12-hour pulse along the traced route had an interesting but misleading result. Pooled daily error in 2026 was 0.127 versus 0.137 for the daily mean. However, WQ4 first-day hourly error was 0.273 versus 0.096. In 2024 even the pooled daily result worsened to 0.215 against 0.189. The upstream signal does not justify deploying this pulse method.

## Can it warn us?

For a deliberately higher analytical threshold of 9.5 mg/L we could test missed and false warnings. In 2026 WQ5 had 259 forecast-day pairs with at least six hours below it. The selected rule missed one and raised 129 false calls. Daily persistence missed 21 with zero false calls. At WQ4 both made zero misses and zero false calls on that screen in 2026, yet the chosen rule missed 111 of 133 such pairs in 2024. Levels close to the threshold dominated. No protective or harmful effect on fish can be inferred.

The next experiment should test short-lead transport of the actual upstream signal separately from its temperature-dependent saturation residual. See [methods](methods.md), the [pre-score design](design.md), [original choice](chosen.json), [transfer seal](evaluated.json) and [offline instructions](reproduce.md).
