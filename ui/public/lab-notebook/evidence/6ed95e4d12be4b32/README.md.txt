# Cool-season test at the Thermalito diversion gate

A short temperature forecast improved in two previously unused autumn periods. The advantage narrowed sooner than expected. Dissolved oxygen estimates deteriorated in both. **Keep the current operational behavior.** These are historical tests against CDEC instruments. No issue-matched competing forecast was identified at WQ4.

| Temperature at WQ4 | First 12 hours in 2024 | First 12 hours in 2026 | Day 14 in 2024 | Day 14 in 2026 |
| --- | ---: | ---: | ---: | ---: |
| Hold latest reading | 0.374 | 0.217 | 1.275 | 0.934 |
| Previous daily mean | 0.351 | 0.235 | 1.245 | 0.874 |
| Repeat daily cycle | 0.407 | 0.309 | 1.245 | 0.874 |
| Earlier direct shear pulse | 0.375 | 0.327 | 1.184 | 0.893 |
| Frozen two-path rule | 0.309 | 0.192 | 1.245 | 0.874 |

These are root mean squared errors in °C. The two-path method shifts from a faster to a slower arrival distribution. From the previous 48 hours it improved the next 12 hours by 17% and 11% relative to holding. It did not pass every check. For the first six hours in 2026 it reduced root error marginally but raised mean absolute error from 0.093 to 0.100°C. At 20 UTC its 12-hour error was 0.242 against 0.233 holding. At day 14 the mean was effectively the previous daily mean. On four disjoint launches each year the 12-hour error declined from 0.277 to 0.263 and 0.274 to 0.134°C. On the same disjoint starts in 2026 repeating the measured daily cycle was better still at 0.099°C.

## Oxygen and duration

The oxygen pulse scored 0.209 against 0.178 mg/L holding in 2024, then 0.208 against 0.146 in 2026. Over the first six hours its mean absolute errors were 0.184 and 0.185, compared with 0.092 and 0.079 for holding. This reverses the two earlier late-season paired results. No previously disputed joint zero appeared in these periods. All WQ4 hours in the new oxygen comparison also had temperature.

Neither 16°C warmth nor oxygen below 6 mg/L persisted for six hours in a verified day. The alternative 9.5 mg/L oxygen screen fired on all 535 repeated forecast-days in 2024. In 2026 it applied to 561 of 582. The pulse missed none and had 21 false calls, compared with 11 misses and 18 false calls for holding. Only 429 decisions remained stable against the ±0.3 scenario and all had the same measured class. This poorly separates biological situations. No species or safety conclusion is warranted.

## Earlier trajectories and uncertainty

The analog comparison requires five previous launches for which every hour of the subsequent 14 days is already known. This worked for 14 and 18 launches respectively. For those starts analog day 14 temperature error was 1.155 versus 1.236°C using the prior daily mean in 2024, but 1.308 versus 0.618 in 2026. Extending the recent weekly trend freely and with damping also failed. These simple evolutions of the last known state could not replace future operators' decisions or weather forcing.

The updated central 80% bands for day 14 became available on 21 starts per year. Temperature coverage reached only 38% and 52%. Oxygen coverage was 52% and 29%. On only two disjoint starts per year could these bands be tested. Wider or narrower bands from the original development period also missed the coverage requirements. These are research diagnostics.

## Support and timing

The station series covered October 23 to December 23. Of 44 scheduled starts per year, 40 and 42 had complete, simultaneous 48-hour records for WQ4 and WQ5. There were 13,410 and 14,106 matched future WQ4 hours including repeated forecasts of the same readings. Each query group contained eight repeated endpoint readings and no conflicts. The civil-clock comparison deliberately excluded the repeated autumn hour. With late observations held back, 39 and 41 launches remained. Archive timestamps cannot establish when a value was available to a forecaster.

The two [CSV checks](formats.json) of August 2–29 in 2021 and 2023 returned the expected headers with no rows. They agree with the earlier JSON evidence for this subset. Other earlier dates remain unverified. This outcome does not establish a sensor failure.

| Evidence | 2024 | 2026 |
| --- | --- | --- |
| Observation records | [Support](support-2024.json) | [Support](support-2026.json) |
| Compared methods | [Scores](replay-2024.json) | [Scores](replay-2026.json) |
| Duration checks | [Alerts](alerts-2024.json) | [Alerts](alerts-2026.json) |
| Interval estimates | [Ranges](range-2024.json) | [Ranges](range-2026.json) |

See [the frozen design](design.md) and [replication instructions](reproduce.md).
