# Better temperature estimates still missed long warm periods

At Robinson Riffle on the Feather River, **accounting for water already on its way and repeating the typical daily pattern of the previous week improved temperature accuracy in both years**. It increased false heat warnings. Keep this combination in research.

We reconstructed 96 overlapping forecasts each autumn with historical air forecasts and archived gauge data. We had already reviewed these dates. No independent water-temperature forecast for the same site and leads was available. The older calendar forecast limits the expected change at the hatchery to the cooling still needed to reach its temperature objective.

## Temperature

Each pair gives the root mean square error in °C over all 14 days and on day 14 alone. Daily means require at least 18 hourly measurements. Hourly comparisons require all 24 hours.

| Assumption | [2024 daily](scores-2024.json) | 2024 hourly | [2026 daily](scores-2026.json) | 2026 hourly |
| --- | ---: | ---: | ---: | ---: |
| Repeat yesterday | 1.175 / 1.031 | 1.235 / 1.100 | 1.423 / 1.696 | 1.646 / 1.920 |
| Earlier calendar forecast | 0.928 / 0.833 | 0.998 / 0.910 | 1.207 / 1.464 | 1.454 / 1.708 |
| Add water in transit | 0.897 / 0.819 | 0.969 / 0.892 | 1.196 / 1.461 | 1.443 / 1.706 |
| Use typical daily pattern only | 0.928 / 0.833 | 0.963 / 0.894 | 1.207 / 1.464 | 1.414 / 1.677 |
| Both changes | 0.897 / 0.819 | 0.933 / 0.877 | 1.196 / 1.461 | 1.403 / 1.674 |

The improvement on day 14 in the 2026 daily mean is only 0.003°C at the precision shown. The timing estimate applies on 91 of 96 starts in each later year. Applying the additional delay to planned changes increased the 2026 average daily error to 1.214°C. Correcting the hourly pattern only when readings were missing also lost ground.

## Exposure and uncertainty

A warm day here had at least six hours over 17.5°C. The ten measured warm days in 2024 and 21 in 2026 appeared in 119 and 233 separate forecast comparisons. The combined estimate reduced missed opportunities from 89 to 88 and from 124 to 106. False calls rose from 37 to 43 and from 125 to 157. Mean absolute error in predicted warm hours during week two increased from 5.1 to 5.2 hours and from 8.7 to 10.0 hours. These measurements describe water at one sensor. They cannot show how long fish occupied that water.

The interval for day 14 based on earlier errors aimed to cover 80% of measured daily means. It covered [85.4% in 2024](bands-2024.json) and [61.5% in 2026](bands-2026.json). For the sixth warmest hour it covered 85.1% and 59.3%. The warning and uncertainty criteria failed. The next independent test needs dated inlet operations and more events in the warm tail.

[Design](design.md) · [Earlier calibration](scores-2023.json) · [2024 timing checks](stress-2024.json) · [2026 timing checks](stress-2026.json) · [Reproduction](reproduce.md)
