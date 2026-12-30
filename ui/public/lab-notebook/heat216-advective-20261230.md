# Does upstream replacement extinguish the local thermometer signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-advective-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A heat pulse through the moving water did not improve the thermometer estimate. Treating a point difference as a water anomaly raised error from 0.769°C to 0.794°C.

## Question

Do measured temperatures forecast better when their influence follows a heat pulse through the actual moving water?

## Method

The atmosphere cools a channel but so does replacement by water from elsewhere. A fixed local derivative misses this replacement. A symmetric heat perturbation can measure the combined response without changing the hydraulic history or confusing it with an actual weather input.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

The 14 additional simulations applied equal and opposite changes to the liquid in channels, pools and bank storage five minutes after issue. The imposed heat had matching magnitude in each pair. Maximum relative budget error was under 3.7 parts per billion and maximum asymmetry was 0.0045°C.

Of 168,192 channel and time sensitivities, 59 exceeded the unit interval before limiting. The calculation kept the earlier heat and identical external inputs, including unperturbed incoming temperatures.

At the additional sites, full pulse decay produced 0.794°C, retaining the earlier treatment of local water cycles produced 0.793°C and applying transported memory only to borrowed changes gave 0.813°C. The common earlier estimate was 0.769°C and holding was 0.983°C. All three lost on day-to-day changes compared to holding.

With a four-hour reporting delay the three errors ranged from 0.806 to 0.831°C against 0.792°C before this change. All three fresh variants also lost at the earlier six gauges.

## Physics

The symmetric derivative tracks the influence of a common water-temperature perturbation under transport and atmospheric heating. It does not track local differences between a bank thermometer and a whole channel.

## Prediction

The reversible pulse was well resolved but hurt the intended prediction. The measurement correction may last even when incoming water replaces a local parcel.

## Decision

Reject replacing the local decay with a transported pulse. Test a persistent location offset separately from movement of water.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The impulse was added at the first five-minute water update. It is a diagnostic, not a real energy input. For each pulse the evidence separates input_J and surface_J from total_J.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_advective.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:20:07.288773+00:00.
- 2026-12-30 · Reject replacing the local decay with a transported pulse. Test a persistent location offset separately from movement of water. Recorded at 2026-12-30T17:24:43.415605+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-advective-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-advective-20261230.json)
