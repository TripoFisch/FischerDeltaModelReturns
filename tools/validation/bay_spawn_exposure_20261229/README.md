# Predicting warm spells along the Sacramento and Feather rivers

**The temperature forecast improved across nine thermometers. The warning system still misses important episodes.** This Sturgeon 2.1.3 research replay covers 78 daily starts in late May, June and July of 2024 and 2026. We launched 14 days at a time and tested 9,464 matched predictions against 1,146 different station-days. Forecasts from adjacent days share measurements.

[Results for each thermometer](comparison.md) · [Methods and biological context](methods.md) · [Where the sensors are](shoreline.md) · [What was fixed before testing](before.json) · [How to repeat it](reproduce.md)

## Which forecasts got closer?

The 2023 development comparison selected a blend of the previous forecast and estimated release responses. The previous study supplied eight sites. We applied the same memory rule at a new ninth site, Robinson Riffle, above the Thermalito outlet. We locked choices before accessing that thermometer's 2024 and 2026 records. The other site records had already been examined.

| Daily water temperature | All 14 days | Second week | Day 14 |
|---|---:|---:|---:|
| Last reading | 0.853°C | 0.945°C | 0.983°C |
| Last daily mean | 0.764°C | 0.860°C | 0.915°C |
| Prior river model | 0.678°C | 0.754°C | 0.780°C |
| Estimate release responses | 0.634°C | 0.700°C | 0.733°C |
| Blend chosen in 2023 | 0.640°C | 0.705°C | 0.731°C |

These values are root mean square errors. Lower is better. The blend reduced pooled two-year error at every thermometer, both overall and on day fourteen. That average conceals losses at Balls Ferry, Bend and Red Bluff in 2024, and at Gridley and Robinson Riffle in 2026. July 2026 launches also lost overall. We found no competing water-temperature forecast for the same stations, starts and dates. NOAA supplied air forecasts.

At three lower Feather sites, allowing the temperature difference across the Thermalito junction to return toward its seasonal pattern cut error from 0.877 to 0.756°C. On the upper Sacramento, simple attempts to anticipate temperature control made errors worse. The [site comparisons](comparison.md) cover both gains and losses.

## What a warm day meant

Our primary screen is a daily average above 17.5°C. It describes water conditions. We have no fish occupancy measurements here. The blend cut daily misses from 325 to 214 while adding 34 false alarms. For warm spells lasting three consecutive days, misses fell from 31 to 20 with one false alarm under either model.

Robinson Riffle illustrates why average accuracy is insufficient. Of 121 measured warm days counted across forecast starts there, the blend caught **four**. Across the three lower Feather thermometers it missed 164 of the 188 daily values above the higher 20.5°C screen. The Sacramento daily averages never crossed 17.5°C on these dates. We also scored cold water below 11°C at the Sacramento sites. The blend missed 153 of 558 cases and raised 92 false alarms. [2024 conditions](exposure-2024.json) · [2026 conditions](exposure-2026.json)

Adding a daily heating cycle to the blend reduced hourly error from 0.979 to 0.687°C compared with a flat daily forecast from the prior method. Of 9,034 complete days, 3,506 had at least six hours above the screen. Misses fell from 1,000 to 205 but false alarms climbed from 61 to 272. The model also overpredicted warm water coinciding with low flow at Gridley. Only eighteen such cases were available across all forecast starts. No comparable warm and low-flow event occurred at Bend.

## Decision

Keep both improvements as research candidates. The cost in false alarms, mixed gauge results and poor uncertainty coverage mean they fail the release checks. On day fourteen, nominal 80% ranges calibrated from full 2023 error trajectories contained the measured temperature only 59.8% of the time with the blend. Matching the preceding conditions raised this to 68.6%. [All uncertainty checks](probability.json)

A likely next step is to distinguish an unusually warm river from a brief afternoon swing and check which misses remain when complete observations well away from the threshold are used. The severe warm episodes, in particular, require further study. No forecast, operational recommendation, fish alert or public score changed.

