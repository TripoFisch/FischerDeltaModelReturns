# What happened at the measurement sites?

All scores use root mean square error. For water levels we calculate each gauge’s error in centimetres, then take their arithmetic mean. For currents the error in centimetres per second includes both horizontal components. A dash means the rules left too little information.

The archived launch schedules contain 14 mornings in 2021, 67 in 2023 and 86 in 2024. Each replay covers hours 1 through 336. Consecutive windows can overlap. Pair counts describe comparisons, including repeated measurements at different leads. They are not counts of independent events.

- **Local** uses an earlier local tide fit for levels or a local mixed point estimator for currents. **NOAA** uses the archived astronomical prediction. **Hold** keeps the last eligible measurement.
- **Higher drag** uses the previous rectangular model with one fixed 1 m/s representative speed. The **earlier** baseline instead uses Sturgeon's original coarsened triangles with 0.5 m/s for drag. **Full** uses the entire connected survey.
- **Ring** uses inside-out simplification with one extra shore ring. **Volume** conserves the wet volume inside each triangle. **Lunar** and **Eight** also calculate drag from the two-component motion of the lunar tide or eight tidal constituents, respectively.
- **Interior** uses the eight-constituent treatment without the extra shore ring. It failed the later check against explicit islands. We keep this predeclared score for completeness.

Every physical water-level prediction receives the mean of its earlier 72 hours of local differences. The most recent eligible observation is one hour before the simulated issue, and a separate check ends five hours before it. The NOAA harmonic prediction lacks that correction. The San Francisco tide supplies the phase and amplitude of the physical model. San Francisco and Point Reyes receive no score.

## Five-gauge mean level error, cm

| Year | Hours | Hold | NOAA | Local | Higher drag | Earlier | Full | Ring | Volume | Lunar | Eight |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2021](levels-2021.json) | 1–336 | 82.03 | 8.55 | 7.22 | 12.59 | 17.00 | 17.39 | 17.14 | 17.31 | 17.64 | 15.73 |
| [2021](levels-2021.json) | 1–48 | 81.93 | 9.33 | 7.09 | 12.28 | 16.65 | 17.05 | 16.80 | 16.97 | 17.29 | 15.39 |
| [2021](levels-2021.json) | 49–168 | 81.46 | 9.43 | 7.83 | 13.31 | 17.82 | 18.22 | 17.96 | 18.13 | 18.48 | 16.55 |
| [2021](levels-2021.json) | 169–336 | 82.45 | 7.60 | 6.79 | 12.14 | 16.48 | 16.87 | 16.62 | 16.79 | 17.10 | 15.22 |
| [2021](levels-2021.json) | 313–336 | 82.14 | 7.49 | 7.29 | 12.20 | 16.60 | 17.01 | 16.76 | 16.93 | 17.21 | 15.33 |
| [2023](levels-2023.json) | 1–336 | 85.05 | 14.67 | 7.35 | 11.79 | 15.54 | 15.94 | 15.70 | 15.87 | 16.08 | 14.27 |
| [2023](levels-2023.json) | 1–48 | 86.18 | 14.48 | 6.28 | 10.95 | 14.88 | 15.30 | 15.05 | 15.22 | 15.43 | 13.56 |
| [2023](levels-2023.json) | 49–168 | 85.37 | 14.66 | 7.22 | 11.79 | 15.48 | 15.88 | 15.64 | 15.81 | 16.02 | 14.22 |
| [2023](levels-2023.json) | 169–336 | 84.26 | 14.72 | 7.73 | 12.01 | 15.76 | 16.16 | 15.92 | 16.08 | 16.30 | 14.50 |
| [2023](levels-2023.json) | 313–336 | 85.53 | 14.74 | 8.05 | 12.14 | 15.93 | 16.34 | 16.09 | 16.26 | 16.48 | 14.68 |
| [2024](levels-2024.json) | 1–336 | 86.10 | 8.23 | 7.23 | 11.90 | 15.63 | 16.02 | 15.78 | 15.95 | 16.17 | 14.38 |
| [2024](levels-2024.json) | 1–48 | 86.99 | 8.21 | 6.40 | 11.24 | 15.10 | 15.51 | 15.26 | 15.43 | 15.64 | 13.81 |
| [2024](levels-2024.json) | 49–168 | 86.64 | 8.30 | 7.31 | 12.16 | 15.87 | 16.26 | 16.02 | 16.19 | 16.42 | 14.62 |
| [2024](levels-2024.json) | 169–336 | 85.28 | 8.22 | 7.36 | 11.87 | 15.58 | 15.96 | 15.73 | 15.89 | 16.11 | 14.34 |
| [2024](levels-2024.json) | 313–336 | 86.58 | 8.04 | 7.90 | 12.08 | 15.72 | 16.09 | 15.86 | 16.02 | 16.24 | 14.51 |

## Whole-period error at each gauge, cm

| Year | Gauge | Paired | Local | NOAA | Higher drag | Earlier | Full | Interior | Eight |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | Alameda | 4,704 | 6.71 | 7.74 | 7.53 | 9.48 | 9.67 | 8.52 | 8.53 |
| 2021 | Richmond | 4,329 | 6.84 | 8.20 | 7.96 | 9.48 | 9.65 | 9.17 | 9.17 |
| 2021 | Redwood City | 4,697 | 7.33 | 8.24 | 16.07 | 13.97 | 14.84 | 12.67 | 12.67 |
| 2021 | Martinez | 4,697 | 7.30 | 9.07 | 14.83 | 25.30 | 25.64 | 23.21 | 23.27 |
| 2021 | Port Chicago | 4,637 | 7.94 | 9.51 | 16.57 | 26.76 | 27.17 | 24.93 | 25.04 |
| 2023 | Alameda | 22,509 | 6.71 | 12.15 | 7.32 | 9.23 | 9.44 | 8.32 | 8.33 |
| 2023 | Richmond | 21,030 | 6.46 | 14.75 | 7.48 | 9.26 | 9.46 | 8.91 | 8.91 |
| 2023 | Redwood City | 22,088 | 7.47 | 14.32 | 17.18 | 11.49 | 12.27 | 10.47 | 10.48 |
| 2023 | Martinez | 22,507 | 7.92 | 16.82 | 12.22 | 22.78 | 23.17 | 20.54 | 20.58 |
| 2023 | Port Chicago | 22,512 | 8.20 | 15.31 | 14.72 | 24.93 | 25.38 | 22.95 | 23.05 |
| 2024 | Alameda | 28,888 | 6.67 | 6.66 | 7.43 | 9.18 | 9.37 | 8.29 | 8.30 |
| 2024 | Richmond | 20,217 | 6.37 | 7.49 | 7.28 | 8.97 | 9.17 | 8.63 | 8.63 |
| 2024 | Redwood City | 28,729 | 7.16 | 8.49 | 17.17 | 12.10 | 12.86 | 11.10 | 11.10 |
| 2024 | Martinez | 28,892 | 7.96 | 9.48 | 12.84 | 23.08 | 23.45 | 20.89 | 20.93 |
| 2024 | Port Chicago | 25,121 | 7.98 | 9.05 | 14.80 | 24.83 | 25.27 | 22.85 | 22.95 |

The eight-constituent shore-ring calculation improved all five stations relative to the earlier coarsening in each calendar. Its 2023 average narrowly beat the NOAA harmonic prediction, 14.27 versus 14.67 cm, while losing at Martinez and Port Chicago. Its Port Chicago error was 51.6% higher for hours 49–168. The [registered stage rule](rims-elevation-plan.md) rejects a large local loss even if the mean improves.

The earlier rectangular high-drag calculation still has a lower mean error. Its 2024 Redwood City error was 17.17 cm compared with 11.10 cm for the new shore-ring calculation. Port Chicago showed the opposite pattern, 14.80 versus 22.95 cm. A larger uniform roughness or reference speed would move error between reaches.

## Local currents at the instruments, cm/s

The table uses the same history requirements for every candidate. A meter is active for the direction check only when the measured along-channel speed exceeds 0.1 m/s in magnitude. Wrong means predicted motion did not have the measured sign. The two columns on the right compare the earlier coarsening and Eight. The suffix b2 is a second instrument bin. A depth-average model gives one prediction at a coordinate, while the instrument can see different velocities at different depths.

| Year | Site | Paired | Hold | Local | Earlier | Full | Volume | Lunar | Eight | Active | Wrong, baseline | Wrong, candidate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023 | [Martinez](vector-2023-s06010.json) | 4,700 | 105.62 | 13.79 | 35.35 | 41.66 | 40.44 | 38.78 | 41.53 | 4,327 | 281 | 412 |
| 2023 | [Southampton](vector-2023-s08010.json) | 0 | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Outer](vector-2023-s09010.json) | 0 | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Inner](vector-2023-s10010.json) | 4,683 | 61.72 | 10.32 | 20.72 | 19.67 | 19.72 | 18.72 | 18.15 | 4,124 | 163 | 69 |
| 2023 | [Southampton b2](vector-2023-s08010_b2.json) | 0 | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Outer b2](vector-2023-s09010_b2.json) | 0 | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Inner b2](vector-2023-s10010_b2.json) | 4,683 | 72.40 | 11.58 | 23.05 | 22.03 | 22.67 | 20.91 | 20.64 | 4,206 | 157 | 51 |
| 2024 | [Martinez](vector-2024-s06010.json) | 17,974 | 98.56 | 14.35 | 34.32 | 39.52 | 39.54 | 37.89 | 40.73 | 16,419 | 977 | 1,548 |
| 2024 | [Southampton](vector-2024-s08010.json) | 24,664 | 68.43 | 11.82 | 19.18 | 21.36 | 20.45 | 19.81 | 19.15 | 21,788 | 882 | 1,133 |
| 2024 | [Oakland Outer](vector-2024-s09010.json) | 8,986 | 45.99 | 12.48 | 17.85 | 19.12 | 19.19 | 20.12 | 19.66 | 6,890 | 293 | 216 |
| 2024 | [Oakland Inner](vector-2024-s10010.json) | 24,106 | 62.12 | 14.68 | 23.35 | 22.53 | 22.30 | 21.81 | 21.27 | 21,692 | 957 | 483 |
| 2024 | [Southampton b2](vector-2024-s08010_b2.json) | 24,664 | 77.08 | 11.84 | 19.94 | 22.02 | 21.63 | 20.92 | 20.19 | 21,789 | 770 | 1,044 |
| 2024 | [Oakland Outer b2](vector-2024-s09010_b2.json) | 8,986 | 46.38 | 13.96 | 18.62 | 19.70 | 19.52 | 19.97 | 19.55 | 6,746 | 245 | 163 |
| 2024 | [Oakland Inner b2](vector-2024-s10010_b2.json) | 24,106 | 67.17 | 14.09 | 23.05 | 22.14 | 22.29 | 21.29 | 20.80 | 21,041 | 813 | 339 |

All four eligible Oakland Inner Harbor comparisons passed against the earlier native grid. At Martinez the 2024 error rose from 34.32 to 40.73 cm/s and directional mistakes increased from 977 to 1,548. Neither a whole-basin change nor a replacement of the local mixed predictor is supported.

## Direct comparison with published harmonic currents, cm/s

The first three numeric columns use only clocks that also have the archived NOAA current prediction. The final two omit local-history and published-data requirements. The candidate in each case is Eight.

| Year | Site | Published pairs | Published | Candidate | No-history pairs | No-history candidate |
|---|---|---:|---:|---:|---:|---:|
| 2023 | [Martinez](vector-2023-s06010.json) | 4,700 | 20.06 | 41.53 | 4,700 | 41.53 |
| 2023 | [Southampton](vector-2023-s08010.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Outer](vector-2023-s09010.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Inner](vector-2023-s10010.json) | 4,683 | 13.65 | 18.15 | 4,683 | 18.15 |
| 2023 | [Southampton b2](vector-2023-s08010_b2.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Outer b2](vector-2023-s09010_b2.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Inner b2](vector-2023-s10010_b2.json) | 4,683 | 14.83 | 20.64 | 4,683 | 20.64 |
| 2024 | [Martinez](vector-2024-s06010.json) | 17,974 | 14.63 | 40.73 | 21,465 | 40.41 |
| 2024 | [Southampton](vector-2024-s08010.json) | 24,664 | 15.80 | 19.15 | 24,664 | 19.15 |
| 2024 | [Oakland Outer](vector-2024-s09010.json) | 8,986 | 13.20 | 19.66 | 10,577 | 19.47 |
| 2024 | [Oakland Inner](vector-2024-s10010.json) | 24,106 | 16.40 | 21.27 | 24,106 | 21.27 |
| 2024 | [Southampton b2](vector-2024-s08010_b2.json) | 24,664 | 15.62 | 20.19 | 24,664 | 20.19 |
| 2024 | [Oakland Outer b2](vector-2024-s09010_b2.json) | 8,986 | 14.89 | 19.55 | 10,577 | 19.59 |
| 2024 | [Oakland Inner b2](vector-2024-s10010_b2.json) | 24,106 | 16.91 | 20.80 | 24,106 | 20.80 |

All ten eligible direct comparisons favored the published harmonic current prediction. Published tides differ from an operational ocean forecast with weather and flow. An archive comparison cannot establish who issued which prediction first.

The [formal comparisons](formal.json), [per-issue sums](issue-sums.npz) and linked year and instrument reports include every supported variant. The no-history, raw published, clock support and depth-filtered checks remain separate.
