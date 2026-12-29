# How much of a win could come from one instrument?

NOAA’s San Francisco water-level problem is a real example. [The station notice](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290) describes how storm-driven sediment deposits around the tide gauge distorted the January–July 2024 measurements, especially near low tide. [The outage study](boundary.md) therefore treats the entire period as unavailable in a separate panel. Keep two questions separate when another difference looks small.

1. Would removing one observation make the other model win?
2. Could errors of some bounded size in all observations together change the result?

[The plan](strait-uncertainty-plan.md) was recorded after the main numerical freeze and before inspecting any transfer errors. [The calculation](margins.py) uses the original forecasts and common target timestamps. It removes one clock from **all** launches that forecast it, then finds the most consequential deletion. To calculate the second bound, sum each candidate’s squared error less its comparator’s squared error. Call this difference D. At each measurement time sum the candidate prediction less the comparator prediction across launches. Denote this scalar or vector by g. Expanding the squares cancels the term in the squared measurement.

The smallest uniform bound that permits a tie is |D| divided by twice the sum of the lengths of the g vectors. If the error must be the same offset at every time, replace that sum by the length of the sum of those vectors. All rows sharing the same observation receive the same perturbation. Repeated targets therefore do not receive incompatible hypothetical errors. This is a conservative stress test allowing the most unfavorable direction at each time. A near-zero denominator with no possible finite change is reported as absent.

## Level margins

Values below are centimetres. “NOAA adjusted” means the published harmonic plus its own recent 72-hour offset. “Variable” allows different errors at different times. “Fixed” applies one constant bias. The final column tests whether the same winner survives after removing the most influential measurement from the comparison to adjusted NOAA.

### 2023

| Gauge | Variable vs control | Variable vs NOAA | Variable vs adjusted | Fixed vs adjusted | Adjusted winner | Survives deletion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 2.52 | 5.63 | 0.48 | 2.26 | 56 terms | Yes |
| San Francisco | 2.79 | 6.11 | 0.62 | 3.96 | 56 terms | Yes |
| Alameda | 3.14 | 5.38 | 0.44 | 3.93 | 56 terms | Yes |
| Richmond | 2.64 | 7.16 | 3.56 | 49.39 | 56 terms | Yes |
| Redwood City | 4.03 | 6.49 | 0.87 | 7.44 | 56 terms | Yes |
| Martinez | 2.13 | 7.75 | 0.35 | 5.73 | NOAA adjusted | Yes |
| Port Chicago | 2.39 | 7.09 | 1.68 | 60.02 | 56 terms | Yes |

### 2024

| Gauge | Variable vs control | Variable vs NOAA | Variable vs adjusted | Fixed vs adjusted | Adjusted winner | Survives deletion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 4.64 | 0.79 | 0.21 | 1.91 | NOAA adjusted | Yes |
| San Francisco | 4.37 | 0.97 | 0.52 | 4.50 | 56 terms | Yes |
| Alameda | 4.97 | 0.32 | 0.37 | 2.89 | 56 terms | Yes |
| Richmond | 4.22 | 1.29 | 1.88 | 9.16 | 56 terms | Yes |
| Redwood City | 5.78 | 0.97 | 0.55 | 4.61 | 56 terms | Yes |
| Martinez | 3.47 | 0.91 | 1.05 | 9.65 | NOAA adjusted | Yes |
| Port Chicago | 3.34 | 1.08 | 0.18 | 1.86 | NOAA adjusted | Yes |

In the 2024 comparison against the original harmonic control, the smallest variable radius is 3.34 cm. Against adjusted NOAA it falls to 0.18 cm. The margins in the second case matter even though both models use exactly the same observations. The 2024 Point Reyes and Port Chicago differences from adjusted NOAA are too small to support a strong claim. [NOAA’s sigma](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html) represents scatter within the measurement. It does not set the total accuracy of the instrument or its geographic support.

## Current margins

The 2024 table uses centimetres per second for errors in the measured velocity vector. A margin below 1 cm/s means the order could reverse under a worst-case measurement error bounded by that amount. Depth remains a prerequisite for a competitor comparison even when a numerical margin is large.

| Meter | Bin | Variable vs control | Variable vs NOAA | Fixed vs NOAA | Depth | Survives deletion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Martinez current | 16 | 5.57 | 0.41 | 1.17 | Nominal | Yes |
| Southampton Shoal | 4 | 3.09 | 4.92 | 18.26 | Matched | Yes |
| Oakland Outer | 4 | 2.59 | 1.25 | 5.03 | Nominal | Yes |
| Oakland Inner | 4 | 3.34 | 2.56 | 3.93 | Matched | Yes |
| Southampton Shoal | 2 | 3.38 | 4.77 | 12.93 | Matched | Yes |
| Oakland Outer | 2 | 2.20 | 1.74 | 6.27 | Matched | Yes |
| Oakland Inner | 2 | 3.83 | 3.52 | 9.98 | Matched | Yes |

These margins hold the predictions fixed. A bad gauge during initialization can change the prediction itself. Neither this calculation nor a low error demonstrates that a meter measures a whole channel. The [development record](develop-margins.json) and [transfer record](transfer-margins.json) retain both horizons, both candidates, missing scatter counts and exact influential target times.
