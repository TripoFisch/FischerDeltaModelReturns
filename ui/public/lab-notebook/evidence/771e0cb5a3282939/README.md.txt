# Earlier errors help flag some warm weeks but hurt overall temperature accuracy

At nine Sacramento and Feather thermometers we tested whether earlier forecasts repeatedly miss heat stored in the same waterway. There were 24 alternative corrections. **None improved both the full fortnight and day 14 across both later years.** The 2023 selection kept the previous model. No forecast or warning changed.

## Temperature comparisons

Each row reports root mean square error in °C, giving each station equal weight. The daily result covers days 1–14. The last column for each year isolates day 14.

| Method | 2024 daily | 2024 day 14 | 2026 daily | 2026 day 14 |
| --- | ---: | ---: | ---: | ---: |
| Last thermometer reading | 0.861 | 0.954 | 0.848 | 1.025 |
| Last daily mean | 0.774 | 0.883 | 0.759 | 0.961 |
| Earlier Sturgeon estimate | 0.662 | 0.733 | 0.623 | 0.740 |
| Decaying local error | 0.677 | 0.738 | 0.657 | 0.761 |
| Shared upstream error | 0.704 | 0.810 | 0.685 | 0.869 |
| Separate incoming and atmospheric heat, short memory | 0.660 | 0.733 | 0.625 | 0.741 |

The last method lowered whole-period error in 2024 after excluding each station and each launch block separately. Its day-14 error rose slightly from 0.73303 to 0.73312°C. In 2026 it lost across the whole fortnight even after deleting any single station. The forecast starts overlap. We compared 4,914 station-days on 65 different dates in 2024 and 4,550 on 64 in 2026.

[2023 selection](selection.json) · [All correction results](transfer.json) · [2024 station errors](errors-2024.json) · [2026 station errors](errors-2026.json) · [2024 sensitivity](stress-2024.json) · [2026 sensitivity](stress-2026.json)

## A useful lead for warm periods

We kept the prior daily peak treatment fixed. The test averages seven daily highs below the Thermalito Afterbay release and looks for a value above 68°F. Across 176 spring predictions per year, a decaying local error lowered definite misses from 70 to 44 in 2024 and from 60 to 45 in 2026. This comparison counts repeated forecasts for the same week separately.

At the observed readings the correction added no false calls relative to the earlier median heating estimate, even if all unresolved dates were cool. Removing each day's highest sample left the improvements intact. Shifting thermometers down 0.3°C removed the guarantee about false calls. Meanwhile the daily temperature errors increased across both years. A threshold improvement in these familiar windows alone does not justify a model change.

[Warm outcomes in 2024](alerts-2024.json) · [Warm outcomes in 2026](alerts-2026.json) · [Weekly temperature limits](../bay_bounded_heat_20261229/README.md)

A model already initialized with the latest reading might hold on to a recent pulse too long. Reapplying yesterday's miss could amplify that problem. A separate test would have to distinguish transient water from continuing heat input. See [methods](methods.md), [scope](design.md) and [replay](reproduce.md).
