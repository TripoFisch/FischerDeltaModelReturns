# Predicting temperatures and discharge below two California dam systems

**The temperature gain transferred to both rivers. Flow remained unreliable during abrupt changes.** Eight upstream thermometers and four discharge gauges provided 34,977 temperature and 17,879 flow comparisons. We built the forecasts from a single starting time and judged each of the next fourteen days against its own measured daily average.

[Methods](methods.md) · [All 75 alternatives](trials.md) · [Day 14 by station](reaches.md) · [Uncertainty and thermal exposure](intervals.md) · [Flow and temperature diagnoses](diagnoses.md) · [Reproduction](reproduce.md)

## How close were the predictions?

Across the 2024 and 2026 challenge periods, we compare the earlier daily mean, the last reading, a seasonal estimate and the forecast selected on 2023. Lower root mean squared error is better. Large errors weigh more heavily than small ones.

Quantity | Lead | Station-days | Last reading | Last daily mean | Seasonal | Locked forecast
---|---|---:|---:|---:|---:|---:
Water °C | All | 34,977 | 0.811 | 0.762 | 1.021 | 0.637
Water °C | Week two | 17,381 | 0.927 | 0.881 | 1.215 | 0.708
Water °C | Day fourteen | 2,480 | 0.973 | 0.935 | 1.315 | 0.718
Flow m³/s | All | 17,879 | 47.35 | 47.74 | 53.60 | 46.83
Flow m³/s | Week two | 8,907 | 55.75 | 56.14 | 63.84 | 54.74
Flow m³/s | Day fourteen | 1,276 | 59.76 | 60.16 | 68.85 | 57.79

We fitted on 2021 and 2022 and chose the two primary forecasts in 2023. We [locked the choices, formulas and evidence](source-lock.json) before fetching measurements for the challenge. These are new comparisons at these stations. The regional weather and some short Feather and Sacramento records had been used in earlier studies. The challenge is historical and the years are not wholly unseen.

The temperature estimate beat both ways of holding the water steady in all eight combinations of calendar, year and river. It beat holding the last reading on day fourteen in 28 of 32 individual gauge comparisons. Only three of eight groups met every requirement. Keswick had a worse result in some periods. The seasonal method handled the Feather spring better in both years.

Flow error fell from 27.16 to 25.25 m³/s against the last reading in 2026 but rose from 61.155 to 61.174 in 2024. Only one of eight groups passed every check. A single week on the Sacramento exposed the cost of missing tributary runoff. [The branch measurements](diagnoses.md) support a separate investigation of Cow Creek and Cottonwood Creek.

## What did the error bars mean?

Enough prior errors existed for 1,571 summer temperature comparisons on day fourteen. Our nominal 80% interval covered **74.28%**, with a mean width of 1.57°C. Flow was covered in 70.07% of 765 cases. The intervals were too narrow during some extreme conditions. No spring day-14 intervals had enough preceding data.

The green indicator's weekly error fell from 0.488 to 0.304 days outside the temperature window. Relative to the last reading the trial reduced false alarms from 1,573 to 613 but **missed 170 additional excursions**. Compared to holding the daily mean it reduced both errors. Neither statistic establishes where fish were present. No observed daily mean was outside the white window, so these data cannot test detection of that kind of excursion.

## Decision

Keep the new methods in research. The uncertainty, adverse station and spring results preclude replacement. No operating release, temperature product, alert or public map changed. Last readings are simple performance baselines. We had no corresponding fourteen-day external forecast at the same stations and issues. Water delivery times are unknown. Only water measurements timestamped through the starting clock entered a forecast, alongside one dated regional weather cycle. Each daily error is counted once per gauge and issue, so consecutive forecasts can share observations.

The [combined results](challenge-comparison.json) and [time-cutoff audit](causality.json) preserve the denominators and tests.
