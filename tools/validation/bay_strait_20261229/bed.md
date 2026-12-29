# What changed when we put the measured bed into the solver?

The [geographic survey](survey.md) found the largest depth discrepancy in west Carquinez. Replacing that one section improves every seasonal comparison against the [three-bank hydraulic control](corridor.md). The bigger effect requires changing two parts together. The mapped route is longer through San Pablo but shorter through Carquinez. When its length is represented alongside the measured Carquinez profiles, the tidal swing comes closer to the observation and arrives at a more realistic time.

All entries are physical replays on the same California discharge calendar, with the original Manning coefficients. We tested two time steps. The table gives the 15-minute results at Port Chicago. Positive lag is late. The 14-day score is absolute water-level RMSE in centimetres. Shape removes each launch mean and the semidiurnal fit compares modeled amplitude to observed amplitude. An em dash indicates unsupported data. The December column is 48-hour **shape** in the [nine supported SFBOFS cycles](archive.md).

## Replacing submerged cross sections

The [section treatment](strait-strait-bed-plan.md) builds submerged top width from the cumulative distribution of surveyed depths. The profile preserves area within 1% and the surface width at mean sea level. Above that level we keep the change in width assumed in C100C. This avoids inferring an inundated floodplain from a mostly submerged terrain layer. The [length study](strait-bay-distance-plan.md) keeps geometry and travel distance as different interventions. The [five-reach study](strait-wet-profile-plan.md) also tests the split between the current and shallower water on remotely measured profiles. The Gate itself retains its earlier effective width in every run because one wide transect reached the map boundary.

| Route | 2023 | Shape | Ratio | Lag min | 2024 | Shape | Ratio | Lag min | Dec shape |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hydraulic control | 14.07 | 12.54 | 0.74 | 2.0 | 14.60 | 12.18 | 0.73 | 2.8 | 14.30 |
| West strait only | 11.89 | 10.24 | 0.85 | -10.4 | 13.74 | 10.19 | 0.84 | -9.7 | 12.48 |
| East strait only | 12.27 | 10.71 | 0.80 | -3.1 | 13.34 | 10.42 | 0.79 | -2.4 | 12.59 |
| Both strait profiles | 12.12 | 10.53 | 0.94 | -18.3 | 14.24 | 10.52 | 0.93 | -17.7 | 13.00 |
| Two strait lengths | 12.75 | 11.23 | 0.80 | -10.7 | 13.96 | 11.00 | 0.78 | -10.1 | 13.29 |
| Strait profiles and lengths | 14.09 | 12.65 | 0.96 | -28.4 | 16.11 | 12.64 | 0.95 | -27.8 | 15.30 |
| Six lengths | — | — | — | — | 14.03 | 11.78 | 0.75 | 5.8 | 13.87 |
| San Pablo length | — | — | — | — | 16.99 | 15.51 | 0.68 | 25.4 | 17.61 |
| Strait profiles, six lengths | — | — | — | — | 12.86 | 9.14 | 0.89 | -8.5 | 11.39 |
| Five new profiles | 19.21 | 17.81 | 1.30 | -26.6 | 20.27 | 16.96 | 1.27 | -25.1 | 19.55 |
| Five, no bank split | 17.46 | 15.98 | 1.27 | -24.2 | 18.60 | 15.00 | 1.25 | -22.3 | 17.35 |
| Five, 4 m split | 21.40 | 19.67 | 1.38 | -23.4 | 22.54 | 18.81 | 1.35 | -21.7 | 21.55 |
| Five, six lengths | 14.52 | 12.90 | 1.27 | -6.7 | 15.87 | 11.97 | 1.24 | -4.9 | 14.07 |
| Local station fit | 9.06 | 6.93 | 1.00 | 0.1 | 6.91 | 5.98 | 0.98 | 1.8 | 8.51 |
| NOAA tide | 13.82 | 7.65 | 1.01 | -1.9 | 9.87 | 6.78 | 0.99 | -0.0 | 8.90 |
| SFBOFS | — | — | — | — | — | — | — | — | 8.03 |

West alone lowers 14.07 to 11.89 cm in 2023 and 14.60 to 13.74 cm in 2024. East alone also clears the seasonal guards. Both together increase the semidiurnal amplitude ratio to about 0.94. The resulting tide arrives about 18 minutes early. The full-period 2024 gain reverses slightly if one launch is omitted. Changing the two strait lengths alone helps, but making the two measured profiles travel over the shorter local path worsens the advance.

Substituting all five measured sections overshoots the observed amplitude. Some cross sections include broad and slow water. A narrow channel can carry most of the longitudinal momentum through shallow connected water, and an open cross section alone cannot specify how much. Both a single velocity and a vertically deeper hydraulic division were tested. Neither resolves this error in the five-section version.

[2023 numerical details](bed-2023.json) · [2024 numerical details](bed-2024.json) · [December comparison](bed-archive.json) · [Section definitions](bed-sections.json) · [Solver checks](bed-audit.json)

## Why did three runs drop out?

During spinup for September 29, 2023, the schematic San Pablo bank went dry six hours after a sudden start in the three runs using its longer path with the original section. Both time steps stopped at the same time. These trials are absent throughout that year's first table. We did not delete the date to recover a score.

The [startup experiment](strait-spin-plan.md) introduces both rivers and the tide gradually over 24 hours, then repeats with 48 hours. Both versions retain the full 96-hour warm-up after that prelude, and the same earlier observations. A third comparison moves the partition from 1.6 m to 4 m below the reference, preserving the common geometry and unchanged start. The [bend experiment](strait-sequence-plan.md) uses 14 intervals along each strait reach. Seven odd positions sit on individual measured sections, the six inner even positions use adjacent depth distributions and the ends keep the nearest profile. An equally fine reference repeats one reach-mean profile.

| Route | 2023 | Shape | Ratio | Lag min | 2024 | Shape | Ratio | Lag min | Dec shape |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Control, 24 h prelude | 14.07 | 12.54 | 0.74 | 2.0 | 14.60 | 12.18 | 0.73 | 2.8 | 14.30 |
| Six lengths, 24 h | 13.70 | 12.26 | 0.76 | 5.4 | 14.03 | 11.78 | 0.75 | 5.8 | 13.87 |
| San Pablo length, 24 h | 17.46 | 16.03 | 0.69 | 24.8 | 16.99 | 15.51 | 0.68 | 25.4 | 17.61 |
| Strait profiles, six lengths, 24 h | 10.97 | 9.37 | 0.91 | -8.9 | 12.86 | 9.14 | 0.89 | -8.5 | 11.39 |
| Strait profiles, six lengths, 48 h | 10.97 | 9.37 | 0.91 | -8.9 | 12.86 | 9.14 | 0.89 | -8.5 | 11.39 |
| Control, 4 m split | 13.55 | 11.95 | 0.75 | 6.2 | 14.32 | 11.63 | 0.74 | 7.6 | 13.69 |
| Strait profiles, six lengths, 4 m | 10.51 | 8.62 | 0.89 | -0.1 | 12.76 | 8.43 | 0.88 | 0.7 | 10.47 |
| Repeated mean, original lengths | 12.12 | 10.53 | 0.94 | -18.3 | 14.24 | 10.52 | 0.93 | -17.7 | 13.00 |
| Variable width, original lengths | 12.08 | 10.49 | 0.94 | -18.2 | 14.18 | 10.48 | 0.93 | -17.5 | 12.94 |
| Repeated mean, six lengths | 10.97 | 9.37 | 0.91 | -8.9 | 12.86 | 9.14 | 0.89 | -8.5 | 11.39 |
| Variable width, six lengths | 10.97 | 9.37 | 0.91 | -8.8 | 12.83 | 9.13 | 0.89 | -8.5 | 11.39 |
| West variable only | 11.87 | 10.24 | 0.85 | -10.3 | 13.70 | 10.18 | 0.84 | -9.6 | 12.46 |
| East variable only | 12.29 | 10.72 | 0.80 | -3.1 | 13.37 | 10.44 | 0.79 | -2.4 | 12.61 |

Both gradual starts kept the bank wet. The largest forecast RMS change between 24- and 48-hour introductions was below 0.001 mm. That indicates a startup issue in this solver. It does not establish year-round inundation in the field.

Extending just the San Pablo length moves the phase too far back. Using the six measured lengths together with both measured strait profiles produces 10.97 and 12.86 cm. Adding the deeper 4 m split in a separate test gives 10.51 and 12.76 cm, with signed lag below a minute in both seasonal samples. Varying the strait geometry within each reach changes the error by only hundredths of a centimetre and falls short of the 1% threshold.

The deeper split still leaves a weak tidal swing and an error of 10.47 cm in the short December shape test. SFBOFS gives 8.03 cm. The local tide fit gives 8.51 cm. The mapped geometry deserves a second inland check at Martinez. It does not establish a better system forecast.

[2023 startup and bend results](sequence-2023.json) · [2024 results](sequence-2024.json) · [Archived-cycle comparison](sequence-archive.json) · [Solver checks](sequence-audit.json)
