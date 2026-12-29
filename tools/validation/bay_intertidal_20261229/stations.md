# What happened at every station?

Each water-level score is a root mean squared error in **cm**. We calculate it at each gauge on the common pairs, then average those five gauge errors. A forecast starts at 09 UTC. The primary test ends input observations at least one hour earlier, and the gap sensitivity uses five hours. The 2021 tests use the 2020 astronomical fit. The 2023 and 2024 ones use the 2022 fit. All controls and changes use identical calendars for a given comparison. These years were examined before this work. They are historical tests with a forecast-like cutoff, subject to revisions and publication delays.

- **Hold** carries forward the last usable observation. **NOAA** uses the published harmonic tide or current prediction on the same clock. No head-to-head against an issued weather-aware forecast is claimed here.
- **Local** uses the earlier site estimates. See the [level reference](../bay_strait_20261229/levels.md) and the [current reference](../bay_strait_20261229/currents.md).
- **Original** is the earlier fixed-drag calculation. **Fixed** uses the [compound drag from the prior tide](../bay_shoal_20261229/README.md) and a constant wet area. The latter is the physical control for every change.
- **Drain** reduces storage for exposed parts of the original surface. **Flood** adds immediate filling of newly accessible parcels. **Lag** gives this added storage a finite filling time. **Cross** adds shallow exchange paths with immediate filling. **Lag + cross** includes both delay and crossings. All use the same horizontal channel depths.

See [the common sampling code](coast_scores.py) and [the decision tables](grade.json). The launch dates, measurement ages, historical support, relaxed flags, separate inland checks, stricter placements, five-hour gaps and spaced starts remain in each year file. Nominal runs overlap. The number of matched hours greatly exceeds the number of independent observations. Repeated readings across launches, successive hours and paired depth bins should not be counted as independent evidence.

## Level errors over the 14 days

The launch requires adequate prior coverage over 59 days, 72 hours and 25 hours. The physical solutions use an earlier mean residual over 72 hours at each gauge to set their offsets. San Francisco drives the tide and receives no score. Point Reyes is outside. Each lead band requires 90% complete observations within a launch. The final day also belongs to week two.

### 600 m grid

| Year | Hours | Hold | NOAA | Local | Original | Fixed | Drain | Flood | Lag | Cross | Lag + cross |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2021](levels-2021.json) | 1–336 | 82.03 | 8.55 | 7.22 | 18.66 | 15.68 | 16.00 | 15.81 | 15.80 | 15.72 | 15.71 |
| [2021](levels-2021.json) | 1–48 | 81.93 | 9.33 | 7.09 | 18.25 | 15.30 | 15.64 | 15.44 | 15.43 | 15.35 | 15.34 |
| [2021](levels-2021.json) | 49–168 | 81.46 | 9.43 | 7.83 | 19.55 | 16.54 | 16.87 | 16.67 | 16.67 | 16.58 | 16.57 |
| [2021](levels-2021.json) | 169–336 | 82.45 | 7.60 | 6.79 | 18.12 | 15.14 | 15.46 | 15.27 | 15.26 | 15.17 | 15.17 |
| [2021](levels-2021.json) | 313–336 | 82.14 | 7.49 | 7.29 | 18.15 | 15.20 | 15.52 | 15.32 | 15.32 | 15.23 | 15.22 |
| [2023](levels-2023.json) | 1–336 | 85.05 | 14.67 | 7.35 | 16.99 | 14.03 | 14.35 | 14.17 | 14.16 | 14.08 | 14.07 |
| [2023](levels-2023.json) | 1–48 | 86.18 | 14.48 | 6.28 | 16.34 | 13.30 | 13.64 | 13.45 | 13.44 | 13.35 | 13.35 |
| [2023](levels-2023.json) | 49–168 | 85.37 | 14.66 | 7.22 | 16.92 | 13.97 | 14.30 | 14.11 | 14.11 | 14.03 | 14.02 |
| [2023](levels-2023.json) | 169–336 | 84.26 | 14.72 | 7.73 | 17.21 | 14.26 | 14.59 | 14.41 | 14.40 | 14.32 | 14.31 |
| [2023](levels-2023.json) | 313–336 | 85.53 | 14.74 | 8.05 | 17.38 | 14.43 | 14.76 | 14.58 | 14.57 | 14.49 | 14.48 |
| [2024](levels-2024.json) | 1–336 | 86.10 | 8.23 | 7.23 | 17.07 | 14.15 | 14.49 | 14.30 | 14.30 | 14.22 | 14.21 |
| [2024](levels-2024.json) | 1–48 | 86.99 | 8.21 | 6.40 | 16.55 | 13.57 | 13.91 | 13.72 | 13.72 | 13.63 | 13.63 |
| [2024](levels-2024.json) | 49–168 | 86.64 | 8.30 | 7.31 | 17.33 | 14.41 | 14.74 | 14.56 | 14.55 | 14.47 | 14.46 |
| [2024](levels-2024.json) | 169–336 | 85.28 | 8.22 | 7.36 | 17.01 | 14.11 | 14.44 | 14.26 | 14.25 | 14.17 | 14.17 |
| [2024](levels-2024.json) | 313–336 | 86.58 | 8.04 | 7.90 | 17.10 | 14.26 | 14.59 | 14.41 | 14.41 | 14.33 | 14.32 |

| Year | Gauge | Paired | Hold | NOAA | Local | Original | Fixed | Drain | Flood | Lag | Cross | Lag + cross |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | Alameda | 4,704 | 89.77 | 7.74 | 6.71 | 9.84 | 8.83 | 8.97 | 8.88 | 8.88 | 8.85 | 8.85 |
| 2021 | Richmond | 4,329 | 80.59 | 8.20 | 6.84 | 9.37 | 8.88 | 8.96 | 8.92 | 8.92 | 8.90 | 8.90 |
| 2021 | Redwood City | 4,697 | 109.94 | 8.24 | 7.33 | 15.16 | 13.82 | 14.71 | 14.21 | 14.23 | 14.11 | 14.12 |
| 2021 | Martinez | 4,697 | 67.65 | 9.07 | 7.30 | 27.64 | 21.71 | 21.95 | 21.78 | 21.75 | 21.63 | 21.60 |
| 2021 | Port Chicago | 4,637 | 62.19 | 9.51 | 7.94 | 31.30 | 25.15 | 25.43 | 25.24 | 25.21 | 25.09 | 25.06 |
| 2023 | Alameda | 22,509 | 90.20 | 12.15 | 6.71 | 9.61 | 8.64 | 8.75 | 8.68 | 8.67 | 8.65 | 8.64 |
| 2023 | Richmond | 21,030 | 81.94 | 14.75 | 6.46 | 9.13 | 8.57 | 8.68 | 8.63 | 8.63 | 8.61 | 8.61 |
| 2023 | Redwood City | 22,088 | 111.94 | 14.32 | 7.47 | 12.42 | 11.26 | 12.09 | 11.66 | 11.67 | 11.57 | 11.59 |
| 2023 | Martinez | 22,507 | 73.47 | 16.82 | 7.92 | 24.63 | 18.73 | 19.00 | 18.83 | 18.81 | 18.68 | 18.65 |
| 2023 | Port Chicago | 22,512 | 67.71 | 15.31 | 8.20 | 29.14 | 22.93 | 23.24 | 23.05 | 23.03 | 22.90 | 22.88 |
| 2024 | Alameda | 28,888 | 90.41 | 6.66 | 6.67 | 9.52 | 8.58 | 8.70 | 8.62 | 8.62 | 8.59 | 8.59 |
| 2024 | Richmond | 20,217 | 82.20 | 7.49 | 6.37 | 8.83 | 8.29 | 8.40 | 8.35 | 8.35 | 8.33 | 8.33 |
| 2024 | Redwood City | 28,729 | 111.81 | 8.49 | 7.16 | 13.06 | 11.94 | 12.79 | 12.35 | 12.37 | 12.27 | 12.28 |
| 2024 | Martinez | 28,892 | 75.22 | 9.48 | 7.96 | 25.01 | 19.17 | 19.44 | 19.27 | 19.25 | 19.12 | 19.10 |
| 2024 | Port Chicago | 25,121 | 70.84 | 9.05 | 7.98 | 28.96 | 22.80 | 23.10 | 22.92 | 22.90 | 22.77 | 22.75 |

### 300 m grid

| Year | Hours | Hold | NOAA | Local | Original | Fixed | Drain | Flood | Lag | Cross | Lag + cross |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2021](levels-2021.json) | 1–336 | 82.03 | 8.55 | 7.22 | 18.97 | 15.85 | 16.18 | 15.98 | 15.97 | 15.85 | 15.84 |
| [2021](levels-2021.json) | 1–48 | 81.93 | 9.33 | 7.09 | 18.56 | 15.47 | 15.80 | 15.61 | 15.59 | 15.47 | 15.46 |
| [2021](levels-2021.json) | 49–168 | 81.46 | 9.43 | 7.83 | 19.87 | 16.72 | 17.05 | 16.85 | 16.84 | 16.72 | 16.71 |
| [2021](levels-2021.json) | 169–336 | 82.45 | 7.60 | 6.79 | 18.43 | 15.31 | 15.63 | 15.44 | 15.43 | 15.30 | 15.29 |
| [2021](levels-2021.json) | 313–336 | 82.14 | 7.49 | 7.29 | 18.45 | 15.36 | 15.68 | 15.49 | 15.48 | 15.36 | 15.34 |
| [2023](levels-2023.json) | 1–336 | 85.05 | 14.67 | 7.35 | 17.28 | 14.18 | 14.51 | 14.33 | 14.32 | 14.20 | 14.19 |
| [2023](levels-2023.json) | 1–48 | 86.18 | 14.48 | 6.28 | 16.63 | 13.45 | 13.79 | 13.60 | 13.59 | 13.47 | 13.46 |
| [2023](levels-2023.json) | 49–168 | 85.37 | 14.66 | 7.22 | 17.21 | 14.13 | 14.45 | 14.27 | 14.26 | 14.14 | 14.13 |
| [2023](levels-2023.json) | 169–336 | 84.26 | 14.72 | 7.73 | 17.51 | 14.42 | 14.74 | 14.56 | 14.55 | 14.43 | 14.42 |
| [2023](levels-2023.json) | 313–336 | 85.53 | 14.74 | 8.05 | 17.68 | 14.60 | 14.92 | 14.74 | 14.73 | 14.61 | 14.60 |
| [2024](levels-2024.json) | 1–336 | 86.10 | 8.23 | 7.23 | 17.37 | 14.31 | 14.64 | 14.46 | 14.45 | 14.34 | 14.33 |
| [2024](levels-2024.json) | 1–48 | 86.99 | 8.21 | 6.40 | 16.85 | 13.73 | 14.07 | 13.88 | 13.87 | 13.75 | 13.74 |
| [2024](levels-2024.json) | 49–168 | 86.64 | 8.30 | 7.31 | 17.63 | 14.57 | 14.90 | 14.72 | 14.71 | 14.59 | 14.58 |
| [2024](levels-2024.json) | 169–336 | 85.28 | 8.22 | 7.36 | 17.31 | 14.27 | 14.60 | 14.42 | 14.41 | 14.29 | 14.28 |
| [2024](levels-2024.json) | 313–336 | 86.58 | 8.04 | 7.90 | 17.40 | 14.42 | 14.74 | 14.57 | 14.56 | 14.44 | 14.44 |

| Year | Gauge | Paired | Hold | NOAA | Local | Original | Fixed | Drain | Flood | Lag | Cross | Lag + cross |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | Alameda | 4,704 | 89.77 | 7.74 | 6.71 | 9.77 | 8.76 | 8.92 | 8.82 | 8.82 | 8.79 | 8.79 |
| 2021 | Richmond | 4,329 | 80.59 | 8.20 | 6.84 | 9.29 | 8.81 | 8.89 | 8.85 | 8.85 | 8.82 | 8.82 |
| 2021 | Redwood City | 4,697 | 109.94 | 8.24 | 7.33 | 15.36 | 13.89 | 14.79 | 14.29 | 14.30 | 14.18 | 14.19 |
| 2021 | Martinez | 4,697 | 67.65 | 9.07 | 7.30 | 28.34 | 22.18 | 22.41 | 22.24 | 22.21 | 21.99 | 21.95 |
| 2021 | Port Chicago | 4,637 | 62.19 | 9.51 | 7.94 | 32.11 | 25.63 | 25.89 | 25.71 | 25.67 | 25.46 | 25.42 |
| 2023 | Alameda | 22,509 | 90.20 | 12.15 | 6.71 | 9.53 | 8.56 | 8.69 | 8.61 | 8.60 | 8.58 | 8.57 |
| 2023 | Richmond | 21,030 | 81.94 | 14.75 | 6.46 | 9.04 | 8.48 | 8.59 | 8.54 | 8.54 | 8.51 | 8.51 |
| 2023 | Redwood City | 22,088 | 111.94 | 14.32 | 7.47 | 12.59 | 11.32 | 12.16 | 11.72 | 11.73 | 11.63 | 11.64 |
| 2023 | Martinez | 22,507 | 73.47 | 16.82 | 7.92 | 25.31 | 19.17 | 19.43 | 19.27 | 19.24 | 19.01 | 18.98 |
| 2023 | Port Chicago | 22,512 | 67.71 | 15.31 | 8.20 | 29.94 | 23.39 | 23.68 | 23.50 | 23.47 | 23.25 | 23.22 |
| 2024 | Alameda | 28,888 | 90.41 | 6.66 | 6.67 | 9.45 | 8.51 | 8.65 | 8.57 | 8.57 | 8.54 | 8.54 |
| 2024 | Richmond | 20,217 | 82.20 | 7.49 | 6.37 | 8.74 | 8.20 | 8.31 | 8.26 | 8.26 | 8.24 | 8.24 |
| 2024 | Redwood City | 28,729 | 111.81 | 8.49 | 7.16 | 13.23 | 12.00 | 12.86 | 12.42 | 12.43 | 12.33 | 12.34 |
| 2024 | Martinez | 28,892 | 75.22 | 9.48 | 7.96 | 25.69 | 19.61 | 19.86 | 19.70 | 19.67 | 19.45 | 19.42 |
| 2024 | Port Chicago | 25,121 | 70.84 | 9.05 | 7.98 | 29.75 | 23.25 | 23.54 | 23.37 | 23.33 | 23.12 | 23.09 |

## Current speed and direction

The vector errors in **cm/s** compare both horizontal components at once. Meter readings retain their native minute. The primary depth is bin 4, except the side-looking Martinez instrument where the sixteenth range bin is used. A second bin at the other sites samples a different depth. A single horizontal average cannot recover a measured vertical profile. The published reference at Martinez is a nominal location match, with no independently confirmed sampling depth. See the individual reports for depth-specific support.

An active comparison has a measured along-channel speed above 10 cm/s in magnitude. The last two columns count incorrect forecast directions on those comparisons for the fixed surface and the delayed crossings respectively. All methods must have usable values in the shared history panel. A launch needs 70% of its hours and a score needs at least four launches in a band. Dashes indicate missing support. Ten of 14 annual meter records support the principal comparison. No 2021 meter archive was used.

### 600 m grid

| Year | Site | Paired | Hold | Local | Original | Fixed | Drain | Flood | Lag | Cross | Lag + cross | Active | Wrong, baseline | Wrong, candidate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023 | [Martinez](vector-2023-s06010.json) | 4,700 | 105.62 | 13.79 | 37.18 | 38.79 | 39.29 | 39.11 | 39.11 | 39.04 | 39.04 | 4,327 | 546 | 551 |
| 2023 | [Southampton](vector-2023-s08010.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Outer](vector-2023-s09010.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Inner](vector-2023-s10010.json) | 4,683 | 61.72 | 10.32 | 25.12 | 23.47 | 23.41 | 23.33 | 23.33 | 23.29 | 23.28 | 4,124 | 112 | 122 |
| 2023 | [Southampton b2](vector-2023-s08010_b2.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Outer b2](vector-2023-s09010_b2.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Inner b2](vector-2023-s10010_b2.json) | 4,683 | 72.40 | 11.58 | 27.70 | 25.34 | 25.75 | 25.51 | 25.52 | 25.47 | 25.48 | 4,206 | 91 | 104 |
| 2024 | [Martinez](vector-2024-s06010.json) | 17,974 | 98.56 | 14.35 | 36.29 | 37.83 | 38.31 | 38.14 | 38.14 | 38.06 | 38.07 | 16,419 | 1,973 | 1,979 |
| 2024 | [Southampton](vector-2024-s08010.json) | 24,664 | 68.43 | 11.82 | 23.57 | 20.03 | 19.93 | 19.89 | 19.87 | 19.83 | 19.81 | 21,788 | 935 | 938 |
| 2024 | [Oakland Outer](vector-2024-s09010.json) | 8,986 | 45.99 | 12.48 | 19.66 | 21.32 | 20.28 | 20.63 | 20.60 | 20.63 | 20.60 | 6,890 | 208 | 171 |
| 2024 | [Oakland Inner](vector-2024-s10010.json) | 24,106 | 62.12 | 14.68 | 26.92 | 25.81 | 25.49 | 25.53 | 25.52 | 25.50 | 25.48 | 21,692 | 657 | 686 |
| 2024 | [Southampton b2](vector-2024-s08010_b2.json) | 24,664 | 77.08 | 11.84 | 22.11 | 20.17 | 20.43 | 20.29 | 20.29 | 20.18 | 20.17 | 21,789 | 774 | 782 |
| 2024 | [Oakland Outer b2](vector-2024-s09010_b2.json) | 8,986 | 46.38 | 13.96 | 19.92 | 21.14 | 20.28 | 20.57 | 20.54 | 20.56 | 20.53 | 6,746 | 159 | 145 |
| 2024 | [Oakland Inner b2](vector-2024-s10010_b2.json) | 24,106 | 67.17 | 14.09 | 26.94 | 25.35 | 25.26 | 25.20 | 25.20 | 25.16 | 25.15 | 21,041 | 507 | 541 |

For these columns the candidate is the delayed crossings solution. The published comparison requires NOAA predictions as well. Removing the requirement for the local estimates' prior meter history can increase the number of usable hours. Those extra rows are a separate test.

| Year | Site | Published pairs | Published | Candidate | No-history pairs | No-history candidate |
|---|---|---:|---:|---:|---:|---:|
| 2023 | [Martinez](vector-2023-s06010.json) | 4,700 | 20.06 | 39.04 | 4,700 | 39.04 |
| 2023 | [Southampton](vector-2023-s08010.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Outer](vector-2023-s09010.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Inner](vector-2023-s10010.json) | 4,683 | 13.65 | 23.28 | 4,683 | 23.28 |
| 2023 | [Southampton b2](vector-2023-s08010_b2.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Outer b2](vector-2023-s09010_b2.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Inner b2](vector-2023-s10010_b2.json) | 4,683 | 14.83 | 25.48 | 4,683 | 25.48 |
| 2024 | [Martinez](vector-2024-s06010.json) | 17,974 | 14.63 | 38.07 | 21,465 | 37.81 |
| 2024 | [Southampton](vector-2024-s08010.json) | 24,664 | 15.80 | 19.81 | 24,664 | 19.81 |
| 2024 | [Oakland Outer](vector-2024-s09010.json) | 8,986 | 13.20 | 20.60 | 10,577 | 20.30 |
| 2024 | [Oakland Inner](vector-2024-s10010.json) | 24,106 | 16.40 | 25.48 | 24,106 | 25.48 |
| 2024 | [Southampton b2](vector-2024-s08010_b2.json) | 24,664 | 15.62 | 20.17 | 24,664 | 20.17 |
| 2024 | [Oakland Outer b2](vector-2024-s09010_b2.json) | 8,986 | 14.89 | 20.53 | 10,577 | 20.40 |
| 2024 | [Oakland Inner b2](vector-2024-s10010_b2.json) | 24,106 | 16.91 | 25.15 | 24,106 | 25.15 |

### 300 m grid

| Year | Site | Paired | Hold | Local | Original | Fixed | Drain | Flood | Lag | Cross | Lag + cross | Active | Wrong, baseline | Wrong, candidate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023 | [Martinez](vector-2023-s06010.json) | 4,700 | 105.62 | 13.79 | 33.90 | 34.44 | 34.97 | 34.76 | 34.77 | 34.76 | 34.77 | 4,327 | 425 | 431 |
| 2023 | [Southampton](vector-2023-s08010.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Outer](vector-2023-s09010.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Inner](vector-2023-s10010.json) | 4,683 | 61.72 | 10.32 | 22.51 | 21.09 | 21.52 | 21.29 | 21.31 | 21.27 | 21.28 | 4,124 | 89 | 100 |
| 2023 | [Southampton b2](vector-2023-s08010_b2.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Outer b2](vector-2023-s09010_b2.json) | 0 | — | — | — | — | — | — | — | — | — | — | — | — |
| 2023 | [Oakland Inner b2](vector-2023-s10010_b2.json) | 4,683 | 72.40 | 11.58 | 26.13 | 24.30 | 25.09 | 24.74 | 24.77 | 24.72 | 24.75 | 4,206 | 67 | 78 |
| 2024 | [Martinez](vector-2024-s06010.json) | 17,974 | 98.56 | 14.35 | 32.49 | 33.09 | 33.61 | 33.40 | 33.41 | 33.40 | 33.41 | 16,419 | 1,514 | 1,538 |
| 2024 | [Southampton](vector-2024-s08010.json) | 24,664 | 68.43 | 11.82 | 25.65 | 21.72 | 21.35 | 21.40 | 21.38 | 21.33 | 21.31 | 21,788 | 632 | 617 |
| 2024 | [Oakland Outer](vector-2024-s09010.json) | 8,986 | 45.99 | 12.48 | 19.10 | 17.96 | 17.97 | 17.93 | 17.93 | 17.92 | 17.92 | 6,890 | 265 | 277 |
| 2024 | [Oakland Inner](vector-2024-s10010.json) | 24,106 | 62.12 | 14.68 | 24.24 | 23.23 | 23.37 | 23.26 | 23.27 | 23.25 | 23.25 | 21,692 | 517 | 541 |
| 2024 | [Southampton b2](vector-2024-s08010_b2.json) | 24,664 | 77.08 | 11.84 | 23.18 | 20.34 | 20.34 | 20.28 | 20.27 | 20.19 | 20.18 | 21,789 | 390 | 370 |
| 2024 | [Oakland Outer b2](vector-2024-s09010_b2.json) | 8,986 | 46.38 | 13.96 | 20.97 | 19.48 | 19.61 | 19.53 | 19.53 | 19.51 | 19.52 | 6,746 | 209 | 213 |
| 2024 | [Oakland Inner b2](vector-2024-s10010_b2.json) | 24,106 | 67.17 | 14.09 | 24.66 | 23.30 | 23.66 | 23.47 | 23.48 | 23.45 | 23.46 | 21,041 | 379 | 405 |

| Year | Site | Published pairs | Published | Candidate | No-history pairs | No-history candidate |
|---|---|---:|---:|---:|---:|---:|
| 2023 | [Martinez](vector-2023-s06010.json) | 4,700 | 20.06 | 34.77 | 4,700 | 34.77 |
| 2023 | [Southampton](vector-2023-s08010.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Outer](vector-2023-s09010.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Inner](vector-2023-s10010.json) | 4,683 | 13.65 | 21.28 | 4,683 | 21.28 |
| 2023 | [Southampton b2](vector-2023-s08010_b2.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Outer b2](vector-2023-s09010_b2.json) | 0 | — | — | 0 | — |
| 2023 | [Oakland Inner b2](vector-2023-s10010_b2.json) | 4,683 | 14.83 | 24.75 | 4,683 | 24.75 |
| 2024 | [Martinez](vector-2024-s06010.json) | 17,974 | 14.63 | 33.41 | 21,465 | 33.14 |
| 2024 | [Southampton](vector-2024-s08010.json) | 24,664 | 15.80 | 21.31 | 24,664 | 21.31 |
| 2024 | [Oakland Outer](vector-2024-s09010.json) | 8,986 | 13.20 | 17.92 | 10,577 | 17.74 |
| 2024 | [Oakland Inner](vector-2024-s10010.json) | 24,106 | 16.40 | 23.25 | 24,106 | 23.25 |
| 2024 | [Southampton b2](vector-2024-s08010_b2.json) | 24,664 | 15.62 | 20.18 | 24,664 | 20.18 |
| 2024 | [Oakland Outer b2](vector-2024-s09010_b2.json) | 8,986 | 14.89 | 19.52 | 10,577 | 19.60 |
| 2024 | [Oakland Inner b2](vector-2024-s10010_b2.json) | 24,106 | 16.91 | 23.46 | 24,106 | 23.46 |

## Acceptance rules

To advance the physical comparison, the average water-level error and second-week error must both fall at least 1%, with no deterioration for hours 1–48 or day 14. No gauge and lead combination can worsen by more than 5%. The improvement must survive leaving out each start, with no deterioration on the earlier-input, flag, spacing and placement checks. Each meter faces separate 1% whole-period and week-two gates, early and final-day limits, and must avoid extra direction errors. The earlier-input and supported spaced tests must also improve.

None of the five changes passed the level test in any year or grid against the fixed surface. The combined delayed crossing solution passed at Oakland Outer Harbor in both 2024 bins on the 600 m grid. On the 300 m grid only Southampton Shoal's primary bin passed, with error down from 21.72 to 21.31 cm/s. The [current records](grade.json) do not support transferring a change between grids. A successful gauge comparison would still need independent verification of section discharge.
