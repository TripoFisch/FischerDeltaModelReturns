# Do the temperature gains repeat in earlier springs?

All forecasts start at 08 UTC on May 26 through June 16. The 22 starts in each year overlap. Their targets precede July. These dates have served as history for later forecasts. We selected the methods before comparing spring forecast errors for these two years.

The reference stops adding weather after five days. **Smooth** uses the last three days of air departures from normal. **Discount** reduces the weight by about 23% each additional day. **Coherence** reduces it whenever the last three days disagree in sign. **Memory** first filters future air departures using each station's heat retention. Every version retains the original water response. No new station coefficient was fitted.

## Paired errors in °C

A station-day needs at least 18 hourly pairs. RMSE is root mean square error. MAE is mean absolute error. P90 is the 90th percentile absolute daily miss. The last two columns test the complete result against each reference, including the worst station and the second week. A pass requires all checks in that group.

Year | Area | Method | Days | RMSE | MAE | P90 | Week 2 RMSE | Day 14 RMSE | vs short | vs seasonal
---|---|---|---:|---:|---:|---:|---:|---:|---|---
2023 | rivers | hold | 1818 | 0.9511 | 0.7790 | 1.5192 | 1.0550 | 1.0665 | - | -
2023 | rivers | seasonal | 1818 | 0.8228 | 0.6453 | 1.4017 | 0.8836 | 0.8856 | - | -
2023 | rivers | short | 1818 | 0.8055 | 0.6313 | 1.3572 | 0.9019 | 0.9277 | - | -
2023 | rivers | smooth | 1818 | 0.7851 | 0.6172 | 1.3168 | 0.8697 | 0.9021 | pass | miss
2023 | rivers | discount | 1818 | 0.7955 | 0.6241 | 1.3345 | 0.8866 | 0.9180 | pass | miss
2023 | rivers | coherence | 1818 | 0.7889 | 0.6197 | 1.3246 | 0.8757 | 0.9019 | pass | miss
2023 | rivers | memory | 1818 | 0.7794 | 0.6134 | 1.2962 | 0.8602 | 0.8970 | pass | miss
2023 | interior | hold | 1804 | 0.8729 | 0.6856 | 1.4616 | 0.9886 | 1.0435 | - | -
2023 | interior | seasonal | 1804 | 0.6537 | 0.5230 | 1.0639 | 0.6540 | 0.6144 | - | -
2023 | interior | short | 1804 | 0.6414 | 0.5111 | 1.0542 | 0.6841 | 0.6699 | - | -
2023 | interior | smooth | 1804 | 0.6255 | 0.4974 | 1.0379 | 0.6593 | 0.6424 | pass | miss
2023 | interior | discount | 1804 | 0.6336 | 0.5043 | 1.0477 | 0.6724 | 0.6596 | pass | miss
2023 | interior | coherence | 1804 | 0.6289 | 0.4992 | 1.0383 | 0.6645 | 0.6390 | pass | miss
2023 | interior | memory | 1804 | 0.6197 | 0.4930 | 1.0317 | 0.6487 | 0.6396 | pass | miss
2024 | rivers | hold | 1486 | 2.0229 | 1.5625 | 3.5995 | 2.5154 | 2.5622 | - | -
2024 | rivers | seasonal | 1486 | 1.6876 | 1.3096 | 2.9540 | 2.0908 | 2.1066 | - | -
2024 | rivers | short | 1486 | 1.5884 | 1.2216 | 2.7668 | 1.9896 | 2.0207 | - | -
2024 | rivers | smooth | 1486 | 1.5690 | 1.2090 | 2.7062 | 1.9622 | 1.9907 | pass | pass
2024 | rivers | discount | 1486 | 1.5808 | 1.2172 | 2.7476 | 1.9792 | 2.0121 | pass | pass
2024 | rivers | coherence | 1486 | 1.5731 | 1.2126 | 2.7177 | 1.9677 | 1.9954 | pass | pass
2024 | rivers | memory | 1486 | 1.5575 | 1.1988 | 2.6863 | 1.9443 | 1.9777 | pass | pass
2024 | interior | hold | 1638 | 1.5294 | 1.1598 | 2.5676 | 1.9135 | 2.0004 | - | -
2024 | interior | seasonal | 1638 | 1.2594 | 0.9985 | 2.1034 | 1.5387 | 1.5236 | - | -
2024 | interior | short | 1638 | 1.1718 | 0.9180 | 1.9855 | 1.4563 | 1.4619 | - | -
2024 | interior | smooth | 1638 | 1.1462 | 0.9051 | 1.9348 | 1.4190 | 1.4138 | pass | pass
2024 | interior | discount | 1638 | 1.1614 | 0.9130 | 1.9655 | 1.4415 | 1.4478 | pass | pass
2024 | interior | coherence | 1638 | 1.1499 | 0.9084 | 1.9401 | 1.4237 | 1.4196 | pass | pass
2024 | interior | memory | 1638 | 1.1380 | 0.8949 | 1.9291 | 1.4065 | 1.4133 | pass | pass

## Temperature excursions

Each pair counts missed and false out-of-range days. The first number is a measured excursion we missed. The second is a forecast excursion that did not appear in the observations. Events include cold and warm days. The same target day can enter more than once at different forecast leads. Both ranges refer only to water temperature. They cannot establish that a fish was present or absent.

Year | Area | Range °C | Observed events / days | seasonal | short | smooth | discount | coherence | memory
---|---|---|---:|---:|---:|---:|---:|---:|---:
2023 | rivers | 9-24 | 0 / 1818 | 0 / 4 | 0 / 4 | 0 / 2 | 0 / 3 | 0 / 2 | 0 / 2
2023 | rivers | 11.9-21.9 | 191 / 1818 | 22 / 76 | 20 / 79 | 21 / 76 | 21 / 76 | 21 / 76 | 20 / 75
2023 | interior | 9-24 | 0 / 1804 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0
2023 | interior | 11.9-21.9 | 138 / 1804 | 63 / 88 | 59 / 96 | 64 / 88 | 60 / 91 | 65 / 88 | 64 / 86
2024 | rivers | 9-24 | 254 / 1486 | 121 / 60 | 118 / 60 | 115 / 64 | 117 / 63 | 116 / 64 | 112 / 64
2024 | rivers | 11.9-21.9 | 722 / 1486 | 261 / 142 | 226 / 144 | 224 / 144 | 226 / 144 | 225 / 144 | 216 / 144
2024 | interior | 9-24 | 381 / 1638 | 204 / 109 | 191 / 103 | 191 / 102 | 191 / 102 | 191 / 101 | 179 / 104
2024 | interior | 11.9-21.9 | 979 / 1638 | 228 / 125 | 213 / 120 | 209 / 124 | 212 / 119 | 210 / 121 | 207 / 130

[Comparison details](may-results.json) include the same counts after setting aside observed days within 0.5°C of a boundary. All primary counts above retain those days. [Locked inputs and methods](may-choice.json), [spring 2026](long-weather.md) and [reproduction instructions](reproduce.md) document the design. Water delivery clocks are unknown. There is no synchronized competitor series for these temperatures.
