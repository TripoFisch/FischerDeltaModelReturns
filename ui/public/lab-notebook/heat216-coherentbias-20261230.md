# Is the remaining error common to otherwise different thermometers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-coherentbias-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Roughly seven tenths of the remaining daily-mean squared temperature error was common to the gauges reporting together.

## Question

Do the poor forecasts move the wrong way together at distant gauges, or do individual observations disagree?

## Method

A shared atmospheric or thermal forcing error should leave related signed departures in several channels. Independent sensor faults, local travel and temperature stratification can leave differences even when a common error is present. A common component cannot identify which source is responsible.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

For the equal physical estimate, simultaneous station means accounted for 70.1% of daily error energy in the earlier six, 67.8% among the other ten and 68.9% in the new-site group. The last group includes dates with only one new station.

Individual daily departures correlated 0.78 with the other group's average at six and 0.75 at ten. Across the ten, subtracting the earlier six stations' contemporaneous errors after verification reduced the daily error norm from 0.748°C to 0.501°C. This is an idealized diagnostic and cannot be forecast.

## Physics

A common error suggests shared forcing, transport or estimator uncertainty. Forecasts borrowing from a shared set of donors may also share errors mechanically. Neither cause is identified by correlation.

## Prediction

These calculations use measured forecast errors after the fact. They do not improve a single issued forecast.

## Decision

Prioritize a check of separately measured atmospheric error while retaining the residual departures at individual gauges.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_coherentbias.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:11:13.601737+00:00.
- 2026-12-30 · Prioritize a check of separately measured atmospheric error while retaining the residual departures at individual gauges. Recorded at 2026-12-30T18:14:43.697507+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-coherentbias-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-coherentbias-20261230.json)
