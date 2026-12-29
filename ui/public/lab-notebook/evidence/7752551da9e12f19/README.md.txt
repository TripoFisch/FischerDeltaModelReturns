# Can we forecast a week of high river temperatures?

The earlier daily and hourly temperature model beat repeating last week's highs in 2024 and lost in 2026. The new treatment of daily heating improved the week ending 14 days ahead in both years. It still missed warm periods and did not reliably help across gauges.

We forecast the average of each day's highest hourly reading across a week. Every reading in the week comes after forecast time. The first score uses forecast days 1–7, the last uses days 8–14. These are retrospective Sturgeon research runs with archived weather inputs. There was no comparable issued water-temperature forecast for these dates and sites.

| Equal-gauge root mean square error | 2024 | 2026 | Week ending on day 14, 2024 | Week ending on day 14, 2026 |
|---|---:|---:|---:|---:|
| Hold the latest water reading | 1.425°C | 1.511°C | 1.511°C | 1.268°C |
| Repeat last week's mean high | 0.878°C | 0.498°C | 1.033°C | 0.525°C |
| Previous hourly model | 0.565°C | 0.613°C | 0.730°C | 0.396°C |
| Use the median daily swing from the last week | 0.566°C | 0.575°C | 0.719°C | 0.382°C |
| Align peak times before averaging, exploratory | 0.564°C | 0.561°C | 0.715°C | 0.385°C |

[2023 selection](chosen.json) · [2024 results](forecast-2024.json) · [2026 results](forecast-2026.json) · [Approach and limitations](methods.md)

## What these numbers mean near Thermalito

The [Feather River staff study](design.md) uses different temperature indices for different Chinook life stages. At the site below Thermalito Afterbay, the 68°F adult immigration index stood out. Seven 2024 predictions covered just **one** fully observed target week in that season. All seven should have signaled a warm week. The prior model missed six, the selected method five. Easing the target requirement to 23 readings per day brought 64 predictions into view. The new method then missed 43, against 51 for the prior model. A missing afternoon measurement could hide a warmer maximum.

In 2026 the seven complete comparisons covered five target dates. Both methods caught four warm predictions without a false alarm. The other indices had no cool comparison cases on the matched observations. We cannot tell how well those would avoid false alarms. The readings describe water at the thermometer. They cannot show which fish were there.

[2024 thresholds](screens-2024.json) · [2026 thresholds](screens-2026.json) · [2024 uncertainty](intervals-2024.json) · [2026 uncertainty](intervals-2026.json)

## Decision

Keep the original hourly model as the control. The 2023 selection improved only three of nine sites in 2024 and seven in 2026. The 2026 Gridley score rests on a single prediction. The strict delay test also lost every launch when just the most recent hour was unavailable. A useful next test would bound the effect of unobserved hours, starting with deliberately removed measurements from complete days.

The [design](design.md), [locked evidence](evaluated.json), [checksums](receipts.json) and [replay guide](reproduce.md) preserve these experiments. No public forecast, temperature alert or operational decision changed.
