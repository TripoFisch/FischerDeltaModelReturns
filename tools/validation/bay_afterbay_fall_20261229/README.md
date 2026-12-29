# Does the delayed heat signal transfer into autumn?

It helped in two of three years. In 2024 the original thermal pulse was closer, particularly on day 14. The [earlier spring and summer trials](../bay_afterbay_heat_20261229/README.md) had found a possible gain from treating the northern and southern parts of Thermalito Afterbay as separate stores. **The new seasons do not justify using this change in the forecast.**

## Lower Feather River

The table shows daily and day-14 root mean square temperature error in °C. Each of three stations has equal weight. Lower is better. The change adds a serial minus mixed reservoir difference to the earlier [pulse forecast](../bay_pulse_seasons_20261229/README.md). Each year has 111 starts with overlapping 14-day windows. We have no matched external water-temperature forecast.

| Method | 2023 daily / day 14 | 2024 daily / day 14 | 2026 daily / day 14 |
| --- | ---: | ---: | ---: |
| Last reading | 1.214 / 1.661 | 1.003 / 1.275 | 1.156 / 1.437 |
| Earlier seasonal forecast | 1.040 / 1.291 | 0.803 / 0.873 | 0.962 / 1.043 |
| Pulse | 1.033 / 1.276 | 0.791 / 0.872 | 0.945 / 1.017 |
| Two-pool change | 1.021 / 1.262 | 0.795 / 0.898 | 0.928 / 1.010 |
| Same change with only air varying | 1.020 / 1.259 | 0.794 / 0.893 | 0.928 / 1.008 |

[2023 scores](scores-2023.json) · [2024](scores-2024.json) · [2026](scores-2026.json) · [All transfer checks](transfer.json)

At FTA, below the release junction, the contribution from changing discharge alone made the forecast worse in every year. During projected cooling the full change reduced mean squared error in all three. During warming it increased that error twice. This split was examined on familiar dates. A test that changes heat loss during cooling would need to include the other seasons and track missed and false warnings.

## Days outside 11.9–21.9°C

The two-pool change took missed daily excursions from 79 to 79 in 2023, 51 to 47 in 2024 and 91 to 89 in 2026. False calls moved from 163 to 165, 60 to 62 and 69 to 68 respectively. The same date can appear at multiple leads. The thermal range is an indicator. No fish movements were observed.

[2023 thermal indicators](events-2023.json) · [2024](events-2024.json) · [2026](events-2026.json)

## A different operating pattern

Storage typically fell on weekdays and rose on weekends in the 2023 and 2024 records when measured by the average daily change. The pattern nearly vanished in 2026. The earlier state report describes the reverse pattern during some operations. Repeating last week's volume changes twice more than doubled the day-14 error of holding the latest volume in every year. The [storage check](weekly.json) measures net change. It cannot identify individual pumping, diversion or generation operations.

[Forecast design](design.md) · [Methods and limitations](methods.md) · [Offline reproduction](reproduce.md)
