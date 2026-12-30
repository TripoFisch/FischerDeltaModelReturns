# Can thermal history survive a four-hour delay across the thermometer network?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-gapbridge-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A four-hour delay need not erase all temperature information. Keeping only genuinely measured earlier histories reduced additional-site error from 1.125°C to 0.794°C.

## Question

When a four-hour observation delay leaves no qualifying upstream temperatures, can a short physical estimate of the missing hours restore a useful point prediction?

## Method

Most of a 25-hour thermal history can still be present even when its last four hours arrive late. A clock rule might erase the whole network. The slow state might be recovered by admitting older measurements, carrying forward a previous day's change or using the water model's own prior tendency.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

At four hours the modeled donor bridge gave 0.798°C against delayed holding at 1.078°C and the channel at 0.979°C. Prior-day changes gave 0.797°C. The delayed local method alone had 1.125°C error.

A bridge using median donor increments gave 0.798°C, winning against both water and holding at nine of ten additional gauges but only four of seven starts. The modeled bridge alone won on three starts.

At two hours the four estimates ranged from 0.782°C to 0.788°C compared with 1.012°C holding. At four hours the original six ranged from 0.581°C to 0.586°C. None beat their earlier local point reference of 0.542°C.

At least four donor channels survived in every case and no matched station needed the minimum-donor fallback. Estimates were unchanged after poisoning every hidden temperature.

## Physics

The loss at the two-hour threshold reflects the freshness gate. Eighty real pre-cutoff samples still convey a slow thermal state. Explicitly projecting the missing temperatures showed little improvement over admitting earlier data directly.

## Prediction

These methods recover much of the delayed forecast but do not consistently beat both controls. The synthetic gaps never counted as thermometer readings.

## Decision

Retain genuine pre-cutoff history as a research control. Check whether measured daily and tidal swings can address the remaining local error before considering any delayed-data policy.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Warm-up projections come from archived simulations and previous-day changes are sensitivity tests. Both use only inputs known by the registered launch under the replay assumptions.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_gapbridge.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:14:20.267257+00:00.
- 2026-12-30 · Retain genuine pre-cutoff history as a research control. Check whether measured daily and tidal swings can address the remaining local error before considering any delayed-data policy. Recorded at 2026-12-30T17:22:51.435943+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-gapbridge-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-gapbridge-20261230.json)
