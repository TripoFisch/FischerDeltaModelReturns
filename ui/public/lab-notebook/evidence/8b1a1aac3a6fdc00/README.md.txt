# A passing heat pulse behaves differently on the two rivers

We tested what happens when Sturgeon begins a forecast near a short-lived peak or trough. Could the model retain the starting temperature too long? The [earlier error study](../bay_heat_traces_20261229/README.md) suggested trying this after repeatedly carrying earlier errors forward failed.

The 2023 selection picked a three-day response to half of a recent pulse. **It improved eight of nine stations in 2026 but made the warm weeks below Thermalito harder to predict.** No candidate met all the checks in both later years.

## How close were the forecasts?

Daily and day-14 numbers are root mean squared errors in °C across nine stations with equal weights. Smaller is better. The two time periods overlap with previous development work.

| Method | 2024 daily | 2024 day 14 | 2026 daily | 2026 day 14 |
| --- | ---: | ---: | ---: | ---: |
| Hold the latest reading | 0.861 | 0.954 | 0.848 | 1.025 |
| Hold the last daily average | 0.774 | 0.883 | 0.759 | 0.961 |
| Original research forecast | 0.662 | 0.733 | 0.623 | 0.740 |
| Selected half pulse | 0.700 | 0.764 | 0.595 | 0.700 |
| Earlier forecasts for the same day | 0.697 | 0.733 | 0.601 | 0.740 |
| Weather-conditioned pulse | 0.663 | 0.728 | 0.605 | 0.714 |

At the five Sacramento stations the selected pulse reduced daily error by 2.1% to 4.4% in 2024. At the four Feather stations it raised error by 9.6% to 13.0%. The selected method increased confirmed missed warm predictions below Thermalito from 70 to 98 in 2024 and from 60 to 80 in 2026. Dropping the highest observation each day left these counts unchanged.

The more selective weather rule tests whether forecast air temperature moves opposite to the recent water departure. It reduced daily error at all five Sacramento thermometers in both later years. It also increased error at every Feather thermometer in 2024 and added ten confirmed warm misses below Thermalito. The contrast warrants an independent seasonal comparison with separate treatment for the two branches at the release junction. The later result was visible before identifying this pattern.

## What the evidence can support

The [earlier-summer fit](calibration.json) measures temperature changes after departures from a seasonal trend. A changing release can replace water at one location. A passing pulse and a partial reset toward typical temperatures can also produce this pattern. The result does not identify how much heat actually left the system.

[Comparison design](design.md) · [Methods](methods.md) · [Selection](selection.json) · [All results](transfer.json) · [2024 warning checks](alerts-2024.json) · [2026 warning checks](alerts-2026.json) · [Reproduction](reproduce.md)

No operating forecast or biological warning changed.
