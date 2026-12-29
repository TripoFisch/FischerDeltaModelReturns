# A shorter cold memory still missed warm weeks

Thermalito Afterbay releases enter the Feather River above Gridley. We tested whether replacing stored water with incoming flow should let the reservoir recover from an earlier cold spell. We also changed the assumed travel paths through storage. **None of 29 variants passed all six seasonal tests.** The calculation gave useful bounds on the effect of water age and no reason to change the model.

## Error at three lower Feather gauges

The table gives root mean square error in °C over all 14 days, followed by day 14 alone. Each gauge has equal weight. Forecast starts overlap, so the number of daily comparisons exceeds the number of measured days.

| Forecast starts | Previous method | Cold memory limited by water replacement | Retain warm departures instead |
| --- | ---: | ---: | ---: |
| [May–July 2023](scores-spring-2023.json) | 1.421 / 1.489 | 1.433 / 1.514 | 1.422 / 1.461 |
| [May–July 2024](scores-spring-2024.json) | 0.809 / 0.800 | 0.819 / 0.821 | 0.762 / 0.727 |
| [May–July 2026](scores-spring-2026.json) | 0.782 / 0.993 | 0.782 / 0.978 | 0.779 / 0.990 |
| [August–November 2023](scores-later-2023.json) | 1.033 / 1.276 | 1.011 / 1.238 | 1.042 / 1.301 |
| [August–November 2024](scores-later-2024.json) | 0.791 / 0.872 | 0.782 / 0.872 | 0.801 / 0.896 |
| [August–November 2026](scores-later-2026.json) | 0.945 / 1.017 | 0.928 / 1.002 | 0.944 / 1.025 |

Each previous method beat holding the final hourly or daily reading in every row on both measures. There is no matching independent forecast of water temperature for these sites.

## What did those gains cost?

The warm alternative cut definite missed weekly heat calls from 70 to 46 at the [outlet-side station in 2024](events-spring-2024.json) and from 60 to 43 [in 2026](events-spring-2026.json). Both years include unresolved weeks. The cold alternative increased misses to 89 and 65. During the later starts all recorded departures from 11.9–21.9°C went below the lower bound. The cold method avoided 15 misses across the three years and added 16 false alarms. These are forecast opportunities, spread over 65 distinct dates with an excursion.

Changing the water-age distribution could make errors worse. A single sharp travel time raised the [2024 early-season](events-spring-2024.json) miss count to 108. The [numerical tests](synthetic.json) recovered the earlier heat equations as time steps shortened. That result alone cannot identify the actual path through the reservoir.

See [all scores and decisions](results.json), [the design](design.md), [methods](methods.md) and [offline replay](reproduce.md). Paths with unsupported states retain the earlier estimate. The average response weights in the path logs include a nominal replacement rate at unsupported launches. No correction was applied at those launches.
