# Should atmospheric moisture follow a forecast front or the previous week?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-moisture-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

All three changes to atmospheric moisture worsened the unadjusted water calculation on average.

## Question

Could the missed multiday changes come from carrying the same near-surface moisture into a much warmer or colder air mass?

## Method

The frozen calculation forecasts air temperature and wind but repeats a weekly local dew point, capped at the air temperature. This holds nearly the same absolute moisture through an abrupt change. If air arrives from a new source, conserving relative humidity, retaining the recent difference between air and dew point, or directly using the issued moisture trajectory each suggests a different latent and long-wave heat exchange.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

Across the earlier six gauges, error rose from 0.816°C to 0.914°C with the preceding relative humidity, 0.921°C with the same air and dew temperature gap, and 0.896°C with the archived forecast dew point. At the other ten the corresponding values were 0.979°C, 1.089°C, 1.096°C and 1.037°C.

Only the archived moisture forecast improved any full-launch comparison, on two of seven in both groups. At ten sites it helped 3 October from 1.184°C to 1.058°C but worsened 3 September from 1.110°C to 1.301°C. All 21 replays kept the heat ledger within four parts in a billion.

## Physics

Changing vapor pressure affects evaporation and downward long-wave heat. A physically plausible change can repair one atmospheric transition and degrade many more.

## Prediction

The three alternatives failed both groups. Energy closure verifies the accounting and does not certify the meteorological input.

## Decision

Reject changing the simulated moisture supply. Check whether point corrections could account for the conflicting response.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_moisture.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:02:24.561178+00:00.
- 2026-12-30 · Reject changing the simulated moisture supply. Check whether point corrections could account for the conflicting response. Recorded at 2026-12-30T18:09:09.604894+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-moisture-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-moisture-20261230.json)
