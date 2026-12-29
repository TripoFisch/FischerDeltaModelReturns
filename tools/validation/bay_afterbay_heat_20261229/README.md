# Passing heat through two reservoirs in series

**Five ways of accounting for delayed heating lowered daily and day-14 temperature errors in both later summers. None passed all of the warm-week checks.** We kept the earlier forecast. The [selection on 2023](selection.json) had already favored that forecast over every new candidate.

We treated the northern and southern parts of Thermalito Afterbay as linked water volumes. Cold water enters at one end and can warm before it leaves. In a separate trial a warmer layer at the surface gave up heat to the passing water. The [satellite observations](../bay_afterbay_surface_20261229/README.md) suggested the question. No image was available to the forecaster.

## The useful change was the difference between the two routes

Each row shows temperature error in °C at three lower Feather thermometers, with equal station weight. Smaller is better. Day 14 is scored separately. The two-pool difference adds the departure from a single well-mixed reservoir to the earlier forecast. This example gives the northern pool one third of the storage and holds the low branch where total flow allows. It was among the later successes. It was **not** the leading changed method in 2023.

| Forecast | 2023 daily / day 14 | 2024 daily / day 14 | 2026 daily / day 14 |
| --- | ---: | ---: | ---: |
| Hold the last reading | 1.842 / 2.371 | 1.078 / 1.159 | 1.002 / 1.326 |
| Earlier Sturgeon forecast | 1.421 / 1.489 | 0.809 / 0.800 | 0.782 / 0.993 |
| Direct two-pool forecast | 1.771 / 1.930 | 1.048 / 1.257 | 1.262 / 1.525 |
| Direct two-pool forecast with surface exchange | 1.635 / 1.802 | 0.886 / 0.973 | 1.021 / 1.285 |
| Two-pool difference | 1.431 / 1.484 | 0.770 / 0.753 | 0.781 / 0.984 |

The [earlier split control](../bay_feather_outlets_20261229/README.md) is also included in each season's file. A correction with strong vertical mixing and the initial flow fractions held fixed was the leading changed pathway in 2023 when expressed as a difference from one pool. It missed the 2024 daily test and the 2026 day-14 test. The nine-station daily error for the simpler example above fell from 0.662 to 0.646°C in 2024 and 0.623 to 0.622°C in 2026, but rose from 0.994 to 0.999°C in 2023.

## Warm weeks near the release

At FTA, the example above reduced definite misses from 70 to 65 in 2024 and 60 to 56 in 2026. The same unresolved temperature records allow one more false alert in 2024 or three more misses in 2026. Five promising changes in the later years are not grounds for selecting a different model after the fact. A separate period needs its own checks.

[2023 temperatures](scores-2023.json) · [2024](scores-2024.json) · [2026](scores-2026.json) · [Warm alerts in 2024](alerts-2024.json) · [2026](alerts-2026.json) · [Forecast transfer](transfer.json) · [Methods](methods.md) · [Reproduction](reproduce.md)
