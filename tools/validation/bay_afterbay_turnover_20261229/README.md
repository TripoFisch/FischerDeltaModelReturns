# Cooling helped in autumn and hurt some warm-week warnings

We tested whether cooler air allows the two sections of Thermalito Afterbay to exchange heat differently. The primary forecast changed the earlier model only when the air forecast showed a cooler final week. A separate extreme scenario retained the coldest projected departure reached so far. **No method passed both the temperature and warning checks across all six periods.**

## Lower Feather River temperature

Each cell gives error over the full fortnight and then day 14 alone. Values are root mean square errors in °C with equal station weights. Smaller is better. These are historical model forecasts. There was no independent issued water-temperature forecast for the same stations and dates.

| Starts | Previous model | Cooling only | Retain the coldest departure |
| --- | ---: | ---: | ---: |
| [May–July 2023](scores-spring-2023.json) | 1.421 / 1.489 | 1.427 / 1.499 | 1.435 / 1.521 |
| [May–July 2024](scores-spring-2024.json) | 0.809 / 0.800 | 0.809 / 0.805 | 0.826 / 0.842 |
| [May–July 2026](scores-spring-2026.json) | 0.782 / 0.993 | 0.779 / 0.984 | 0.779 / 0.953 |
| [August–November 2023](scores-later-2023.json) | 1.033 / 1.276 | 1.013 / 1.246 | 1.002 / 1.223 |
| [August–November 2024](scores-later-2024.json) | 0.791 / 0.872 | 0.789 / 0.875 | 0.774 / 0.851 |
| [August–November 2026](scores-later-2026.json) | 0.945 / 1.017 | 0.935 / 1.011 | 0.922 / 0.988 |

Retaining cold anomalies helped the later comparisons, including the final day in all three. It raised false calls for daily means outside 11.9–21.9°C from 163 to 171, 60 to 64 and 69 to 74, respectively. The same rule raised definite missed [warm weekly forecasts below the release in 2024](events-spring-2024.json) from 70 to 90. Adjacent starts count the same thermal event several times.

## Did surface turnover explain it?

Allowing the colder surface to mix into deeper water after each step did change some modeled release temperatures. In the later 2024 season the changes reached 1.12°C when using three successive air intervals. Yet the three-site daily error increased from 0.791 to 0.797°C. There are no direct depth observations here. The timing, intake and forcing would all need independent checks.

The cold anomaly comparison offers a reason to examine how long heat persists during cooling or reheating. Keep the earlier forecasts and alerts unchanged. The [full comparison](results.json), [design](design.md), [methods](methods.md) and [offline replay](reproduce.md) retain all alternate outcomes.
