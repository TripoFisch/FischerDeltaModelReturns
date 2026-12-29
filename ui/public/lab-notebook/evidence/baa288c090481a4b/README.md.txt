# The autumn temperature change differed sharply between years

The hatchery water barely changed at September 1 in 2021. It cooled by 1.78°C in 2022. The earlier [operating objective](../bay_riffle_target_20261229/design.md) fell by 3.33°C. A forecast that always applied all of that change was too cold on many starts.

**Keep the existing forecast.** The alternatives improved some tests and failed others. The fish-barrier discharge archive in [2021](stations-2021.json) starts August 30. Only 66 of 96 starts had enough information to represent the two paths into the river, below the 80% requirement. In [2022](stations-2022.json), the lower-river calculation could run at 95 starts.

## Temperature against thermometers

Each pair gives the root mean square error over all 14 days and on day 14 alone, in °C. The upstream trial spreads the change over three days ending at the deadline. It stops cooling if the measured water is already cold enough. The lower-river trial sends the scheduled change down the river and through a mixed volume representing Thermalito Afterbay. Both [2021](points-2021.json) and [2022](points-2022.json) use fixed starting flow and no projected air change.

| Year and site | Last hourly reading | Last daily mean | Calendar change alone | Trial |
| --- | ---: | ---: | ---: | ---: |
| 2021 hatchery | 0.576 / 0.692 | 0.612 / 0.730 | 1.198 / 1.551 | 0.612 / 0.730 |
| 2022 hatchery | 1.080 / 1.157 | 0.957 / 1.073 | 1.006 / 1.168 | 0.846 / 0.994 |
| 2021 Robinson Riffle | 0.972 / 1.285 | 0.811 / 1.119 | 0.837 / 1.081 | 0.811 / 1.119 |
| 2022 Robinson Riffle | 0.996 / 1.211 | 0.909 / 1.089 | 0.993 / 1.225 | 0.881 / 1.115 |
| 2021 lower three stations | 1.117 / 1.578 | 1.146 / 1.611 | 1.141 / 1.589 | 1.141 / 1.588 |
| 2022 lower three stations | 1.008 / 1.545 | 1.111 / 1.674 | 1.113 / 1.656 | 1.123 / 1.659 |

## Six hours above 17.5°C

At Robinson Riffle, no complete day in [2021](exposure-2021.json) crossed this threshold for six hours. [2022](exposure-2022.json) had 27 such dates. Across repeated starts, the ramp cut false warnings from 139 to 50 but missed 61 exposures, up from 34. A daily mean above 65°F occurred on one distinct complete date through September. Both methods missed it.

The 80% intervals from 2023 covered [77.1%](intervals-2021.json) and [80.2%](intervals-2022.json) of day-14 riffle readings, but only 57.3% and 61.7% just downstream of the Afterbay. These are tests of transfer to earlier observations. They could not have been issued then. There was no matching published water-temperature forecast to compare.

[Design](design.md) · [Methods](methods.md) · [Observed timing in 2021](timing-2021.json) · [Observed timing in 2022](timing-2022.json) · [Reproduction](reproduce.md)
