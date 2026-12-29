# A temperature interval that looks right overall can still mislead

We kept the [late-season pulse forecast](../bay_pulse_seasons_20261229/README.md) fixed. One alternative produced 80–82% coverage in every matched day-14 comparison against an 80% target. Yet its early forecasts and individual thermometers were uneven, and wider intervals sometimes made it less useful. **Keep the method in research.**

## How much water-temperature uncertainty did the ranges cover?

The comparison uses 2023 error paths at the same thermometer. Select the paths that most closely resemble the present time of year, initial water movement, projected water drift and forecast air change. Adjust their spread using three-day errors that were already measured by the launch. Width is the average total span in °C. Lower interval score rewards narrower forecasts but penalizes values falling outside the interval.

| River and year | Day-14 pairs | Earlier coverage | Test coverage | Earlier width | Test width | Earlier score | Test score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sacramento 2024 | 353 | 79.9% | 80.5% | 1.139 | 1.249 | 1.904 | 1.995 |
| Sacramento 2026 | 340 | 80.3% | 82.1% | 1.306 | 1.704 | 1.796 | 2.021 |
| Feather 2024 | 210 | 90.5% | 80.0% | 2.887 | 2.349 | 3.181 | 3.154 |
| Feather 2026 | 221 | 100% | 81.0% | 3.215 | 2.857 | 3.215 | 3.706 |

Before there were 20 verified day-14 errors in the current season, the test covered only 61.2% and 57.6% at Sacramento sites. At Feather sites it covered 100% and 73.5%. In 2026, even on later matched launches, Sacramento station coverage ranged from 63.6% at Keswick to 89.6% at Balls Ferry. The remaining errors also have direction. In 2024 Sacramento water was colder than the test interval 64 times and warmer only five times. In 2026 Feather water was warmer 37 times and colder five times.

[2024 bands and tails](bands-2024.json) · [2026 bands and tails](bands-2026.json) · [Station order](../bay_pulse_seasons_20261229/response.json)

## Would a thermal warning improve?

For days 8–14, the same historical trajectories miss 14 of 308 Sacramento weeks with at least one day outside 11.9–21.9°C in 2024. The temperature forecast alone misses 54. False calls rise from zero to five. In 2026 the test still misses 27 of 57 such weeks while false calls rise from 13 to 45. Overlapping forecasts count separately. The thermal windows are water measurements, without corresponding observations of fish.

On all eight matched river, week and year comparisons, preserving a trajectory's sequence improves the probability score over randomly reordering the same forecasts from day to day. That finding supports retaining the sequence. The historical library itself still misses the transfer to a different year.

[2024 excursions](events-2024.json) · [2026 excursions](events-2026.json) · [Methods](methods.md) · [Rules](design.md) · [Replay](reproduce.md)

The operating model, its intervals and its warnings remain unchanged.
