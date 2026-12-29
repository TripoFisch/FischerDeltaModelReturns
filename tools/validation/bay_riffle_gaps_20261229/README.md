# A late thermometer report can erase a day of temperature variation

**The previous hourly forecast used a flat temperature whenever the latest day had any gaps.** A single missing report therefore removed the expected afternoon peak. Using the median pattern of the previous six complete daily slots reduced hourly error in the delay test. It also introduced additional false warnings.

This is a stress test. We removed readings from the launch record and left the future observations intact. Of the 96 starts each year, only [two in 2024](main-2024.json) and [five in 2026](main-2026.json) had a naturally incomplete but still usable day. Neither year met the requirement of ten such starts for a field claim.

## When the last reading is an hour late

The temperature column gives hourly root mean square error in °C for all 14 leads and day 14 alone. A warm day requires at least six hours above 17.5°C. The counts include multiple forecasts of the same day. There were ten distinct warm dates in 2024 and 21 in 2026.

| Test | Error | Missed warm days | False warnings |
| --- | ---: | ---: | ---: |
| [2024, previous estimate](embargo-2024.json) | 1.172 / 1.084 | 114 | 8 |
| 2024, recent typical pattern | 0.965 / 0.897 | 89 | 33 |
| [2026, previous estimate](embargo-2026.json) | 1.514 / 1.711 | 226 | 21 |
| 2026, recent typical pattern | 1.413 / 1.664 | 115 | 146 |

The raw 2026 record gave 1.454°C hourly error, rising to 1.470°C with the proposed fallback. Under the alternative civil clock in [2024](civil-2024.json) and [2026](civil-2026.json), the typical pattern reduced hourly error but again gave more false calls. Keep the current rule pending a larger test on genuine gaps.

## Which holes matter?

For a six-hour gap around midday, fitting two periodic temperature waves to the remaining hours reduced error in the masked readings from [0.838 to 0.170°C](peak-2024.json) and [1.282 to 0.495°C](peak-2026.json). For losses spaced every four hours, simple interpolation gave only [0.046°C](regular-2024.json) and [0.138°C](regular-2026.json) error. Removing [the first six hours](early-2026.json) gave larger uncertainty. No treatment recovered the actual missing readings of a faulty gauge.

We used only dated air forecasts and observations available to each reconstructed launch. Delivery times for the archived observations are unknown. There was no matching issued water-temperature competitor for these tests.

[Design](design.md) · [Methods](methods.md) · [2023 development record](main-2023.json) · [Reproduction](reproduce.md)
