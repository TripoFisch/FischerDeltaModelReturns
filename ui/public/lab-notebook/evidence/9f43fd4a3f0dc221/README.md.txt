# The warm side of Thermalito Afterbay

During a missed warm period on June 15, 2026, Landsat saw a surface temperature of 27.76°C near the outlet side of the reservoir. Farther away it was 22.95°C. The downstream river thermometer read 19.56°C near the same time. **Substituting the warm surface for the water leaving the gate would be a large error.**

## What we could actually see

Fifteen scenes were chosen before examining temperatures. Six survived the primary inland water and uncertainty checks in both areas. The other nine remain in the [support table](surface.json), including all three scenes from 2024. This does not establish typical conditions in those years. The distance bands are measured from the old outlet-channel gauge. The far belt includes water to the west as well as the north.

| Overpass | 0.5–2 km from outlet reference | Over 5 km away | Difference | FTA downstream | Inferred outlet |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 11, 2021 | 30.04 | 29.70 | +0.35 | 18.56 | N/A |
| July 22, 2022 | 27.59 | 26.04 | +1.55 | 19.28 | N/A |
| July 1, 2023 | 29.04 | 26.24 | +2.81 | 17.89 | 19.19 |
| July 25, 2023 | 26.94 | 23.83 | +3.11 | 20.61 | 21.47 |
| June 15, 2026 | 27.76 | 22.95 | +4.81 | 19.56 | 20.08 |
| July 17, 2026 | 24.24 | 20.92 | +3.32 | 17.06 | 17.11 |

Units are °C. Differences use unrounded numbers. The last column assumes complete mixing, exact volumes and no heat or delay between the gauges. It is a diagnostic calculation. We have no matching modern thermometer at the outlet in these data. See the [gauge comparison](gauges.json) and [conditions for the calculation](methods.md).

## How much confidence does this deserve?

The southern end was warmer on all six dates. The median difference was 2.96°C. Equal weighting of 300 m grid squares gave 2.76°C. Redefining both areas by northward distance alone reduced that contrast to 0.76°C. Under a severe test that assigns opposite temperature errors to the two ends, the southern advantage remains in only two images. The [sensitivity tests](sensitivity.json) do not support a fixed correction.

The [launch audit](launches.json) found eight starts with a usable scene acquired in the preceding seven days. **None of the 117 starts had a sufficiently recent product with all publication checks satisfied.** The June 15, 2026 image was processed June 17 and catalogued June 25. We cannot credit the forecast with advance warning.

The surface pattern supports testing separate pathways for the incoming cold water and the heat stored near the outlet. The measurements leave the depth and temperature of the actual withdrawal unresolved. No forecast or alert changed.

Landsat data courtesy of the U.S. Geological Survey. [Comparison plan](design.md) · [Scene selection](scenes.json) · [Water geometry](geometry.json) · [Replay](reproduce.md)
