# What happens when every thermometer arrives late?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-networklag-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A blanket one-hour admission rule eliminated all thermal donors under a two-hour reporting delay. At four hours the fallback lost to simply holding the delayed measurement.

## Question

Does the previously promising temperature transfer still beat holding when the donor temperatures and the target records are delayed together?

## Method

A local delay alone omits a second route for late measurements to affect a forecast. Regional guidance draws on six temperature estimates built from observed thermal histories, near-term solar exposure and the modeled evolution. If the entire observation network is late, the estimate at every intermediate step has to be rebuilt.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

At the additional gauges, the damped point estimate had 0.789°C error with fresh readings and 0.784°C with a one-hour delay. The latter beat 1.002°C holding but beat both holding and water on only three dates.

With two hours of delay the fallback gave 1.009°C versus 1.012°C holding. With four hours, 1.125°C compared with 1.078°C holding and 0.979°C unadjusted water.

Earlier gauges went from 0.582°C fresh to 0.801°C after a four-hour delay. Fresh error remained above the earlier established 0.542°C local point comparison.

Five or six donors usually passed with timely data. None passed at two or four hours. Replacing all unavailable temperatures by extreme values left every delayed forecast unchanged.

## Physics

The cutoff removes the entire donor network when its last required sample is too old. This is a screen on recent data. It does not show that the physical channel or a particular instrument failed.

## Prediction

Actual receipt times are unavailable, so these are controlled simultaneous delays. Each holding comparison uses the same allowable thermometer cutoff as the point estimate.

## Decision

Reject the unchanged one-hour admission test for late data. Test whether genuine observations from the remaining 25-hour history can rescue the thermal state.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_networklag.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:05:12.017691+00:00.
- 2026-12-30 · Reject the unchanged one-hour admission test for late data. Test whether genuine observations from the remaining 25-hour history can rescue the thermal state. Recorded at 2026-12-30T17:22:19.163140+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-networklag-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-networklag-20261230.json)
