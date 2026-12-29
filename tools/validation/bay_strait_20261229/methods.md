# Separating the clock from the background level

Each step was registered before its own scores were calculated. Early comparisons use the same development dates. They compare alternatives on common dates. [Station measurements](levels.md) give absolute and centered errors.

* **Reference.** Use the 15 frequencies retained in the Bay extension, plus the 72-hour mean water-level residual. The no-offset and held-reading comparisons show what the mean and the tide contribute separately.
* **Tidal groups.** Fit a residual on 59 days of earlier data. Estimate each resolvable sine and cosine, then constrain movement to an amplitude gain and a quadrature term shared within diurnal, semidiurnal, third and fourth groups. A second calculation averages two half-window estimates. None adjusts a clock with target readings. [Registration](strait-carrier-plan.md).
* **Slow water.** Compare 25-hour persistence and 36-hour relaxation toward a 29.5-day background, either local or shared with a three-station coastal median. [Registration](strait-pressure-plan.md).
* **Marsh shape.** Calculate mapped volumes from tidal height, centered filling rates from predicted volumes and separate influences on filling and draining. Regress only the response that existing tide columns cannot represent. Compare these against the grouped fit. [Registration](strait-storage-plan.md) and [mapped sources](shore.md).
* **Astronomy.** Fit exact astronomical arguments and nodal changes on the same 15 carriers. Increase to 54 resolvable higher-frequency lines, retaining angular speeds of 9 to 144 degrees per hour. Also calculate those 54 as constant-frequency sinusoids. Restore the slow lunar terms to form the primary 56-line test, or update the 54-line fit by tidal family. [Registration](strait-astronomy-plan.md) and [frequencies and conditioning](orbit-fit-hourly.json).
* **Damped pressure proxy.** Add the departure of the most recent 25 hours from the previous 72-hour mean, damped on a 36-hour timescale. Alternatives separate a spatially common departure from a local one, and project the latest change from the preceding 25-hour interval. These are residuals of water levels. Measured atmospheric pressure enters only [the separate weather trial](strait-weather-plan.md). [Pulse plan](strait-pulse-plan.md) and [combined tests](strait-synthesis-plan.md).

## Forecast errors by mechanism

All numbers below are centimetres of station-mean RMSE. The second week and the first 48 hours are shown separately. A centered shape comparison removes a single mean from each complete run.

| Method | 2023 all | First 48 h | Week 2 | Shape | 2024 all | First 48 h | Week 2 | Shape |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 15 terms plus 72 hours | 8.70 | 7.71 | 9.05 | 7.28 | 9.68 | 9.21 | 9.65 | 8.79 |
| 15 terms only | 14.85 | 14.60 | 14.96 | 7.28 | 10.53 | 11.00 | 10.08 | 8.79 |
| 25 hours | 8.79 | 7.37 | 9.27 | 7.28 | 10.11 | 8.92 | 10.12 | 8.79 |
| Monthly background | 8.94 | 7.53 | 9.39 | 7.27 | 10.14 | 9.16 | 10.22 | 8.79 |
| Monthly background and common pulse | 8.94 | 7.56 | 9.39 | 7.27 | 10.14 | 9.17 | 10.22 | 8.78 |
| Separate 59-day harmonics | 8.73 | 7.35 | 9.05 | 7.26 | 9.18 | 8.35 | 9.11 | 8.18 |
| Four tidal groups | 8.52 | 7.41 | 8.89 | 7.07 | 9.46 | 8.84 | 9.42 | 8.55 |
| Two half records | 8.52 | 7.41 | 8.89 | 7.07 | 9.46 | 8.85 | 9.43 | 8.55 |
| Groups and mapped volume | 8.60 | 7.45 | 8.96 | 7.13 | 9.42 | 8.81 | 9.40 | 8.54 |
| Groups and filling rate | 8.46 | 7.35 | 8.84 | 7.00 | 9.43 | 8.82 | 9.40 | 8.52 |
| Groups and separate draining | 8.60 | 7.43 | 8.95 | 7.10 | 9.37 | 8.77 | 9.34 | 8.51 |
| 15 astronomical terms | 8.52 | 7.51 | 8.89 | 7.08 | 8.81 | 8.22 | 8.83 | 7.82 |
| 54 fixed terms | 7.91 | 6.65 | 8.11 | 6.11 | 8.33 | 7.89 | 8.26 | 7.13 |
| 54 astronomical terms | 7.69 | 6.37 | 7.90 | 5.83 | 7.32 | 6.70 | 7.29 | 5.93 |
| 54 and updated groups | 7.56 | 6.16 | 7.80 | 5.67 | 7.35 | 6.68 | 7.34 | 5.97 |
| 56 astronomical terms | 7.26 | 6.08 | 7.65 | 5.47 | 7.04 | 6.29 | 7.14 | 5.78 |
| 56 and updated groups | 7.12 | 5.86 | 7.55 | 5.30 | 7.07 | 6.26 | 7.19 | 5.82 |
| 56 and damped slope | 7.19 | 5.61 | 7.65 | 5.42 | 7.00 | 5.87 | 7.14 | 5.71 |
| 56 with groups and slope | 7.05 | 5.37 | 7.55 | 5.25 | 7.03 | 5.84 | 7.19 | 5.75 |
| 56 with groups and damped pulse | 7.07 | 5.48 | 7.55 | 5.26 | 7.02 | 5.85 | 7.19 | 5.76 |
| Groups and short offset | 8.47 | 7.12 | 8.89 | 7.04 | 9.42 | 8.51 | 9.42 | 8.50 |
| Groups and coastal offset | 8.47 | 7.13 | 8.89 | 7.04 | 9.41 | 8.51 | 9.42 | 8.50 |
| Groups and damped slope | 8.46 | 7.03 | 8.89 | 7.03 | 9.42 | 8.49 | 9.42 | 8.50 |
| 54 and short offset | 7.62 | 5.92 | 7.90 | 5.77 | 7.26 | 6.24 | 7.29 | 5.86 |
| 54 and coastal offset | 7.63 | 5.96 | 7.90 | 5.78 | 7.26 | 6.29 | 7.29 | 5.87 |
| 54 and damped slope | 7.60 | 5.77 | 7.90 | 5.75 | 7.25 | 6.19 | 7.29 | 5.84 |

The broad 54-term fit without slow tides failed at least one development guardrail. Restoring Mf and MSf was more reliable. The filling rate offered the most promising storage response. Its incremental gain over the grouped fit was too small for the registered threshold. All three short pulses passed the separate 48-hour checks on the grouped and 54-line bases. A short pulse helped early forecasts but a combination on the 56-term basis did not beat that basis reliably into week two. No pool or flow calculation in the production model changed.

## Two-hour portability

The typical Bay field archive stores every second hour. An hourly solution could require unavailable information. We independently fitted each calendar parity and dropped all periods shorter than 5 hours from this panel, leaving **46** astronomical constituents. One version keeps hourly recent observations. A stricter version also takes the last three days at two-hour cadence. Targets are always the original hourly measurements. [Registration](strait-cadence-plan.md), [even-hour fit](orbit-fit-0.json), [odd-hour fit](orbit-fit-1.json).

| Training | Recent | Constituents | 2023 all | 2023 shape | 2024 all | 2024 shape |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Even | 1 h | 15 fixed | 8.70 | 7.28 | 9.68 | 8.79 |
| Even | 1 h | 15 astronomical | 8.52 | 7.08 | 8.81 | 7.82 |
| Even | 1 h | 44 fixed | 7.94 | 6.16 | 8.38 | 7.19 |
| Even | 1 h | 44 astronomical | 7.72 | 5.87 | 7.38 | 6.01 |
| Even | 1 h | 46 astronomical | 7.29 | 5.52 | 7.10 | 5.86 |
| Even | 2 h | 15 fixed | 8.70 | 7.28 | 9.68 | 8.79 |
| Even | 2 h | 15 astronomical | 8.53 | 7.08 | 8.81 | 7.82 |
| Even | 2 h | 44 fixed | 7.95 | 6.16 | 8.39 | 7.19 |
| Even | 2 h | 44 astronomical | 7.73 | 5.87 | 7.39 | 6.01 |
| Even | 2 h | 46 astronomical | 7.30 | 5.52 | 7.11 | 5.86 |
| Odd | 1 h | 15 fixed | 8.70 | 7.28 | 9.68 | 8.80 |
| Odd | 1 h | 15 astronomical | 8.53 | 7.08 | 8.81 | 7.82 |
| Odd | 1 h | 44 fixed | 7.94 | 6.15 | 8.38 | 7.19 |
| Odd | 1 h | 44 astronomical | 7.72 | 5.87 | 7.37 | 6.00 |
| Odd | 1 h | 46 astronomical | 7.29 | 5.51 | 7.10 | 5.85 |
| Odd | 2 h | 15 fixed | 8.70 | 7.28 | 9.68 | 8.80 |
| Odd | 2 h | 15 astronomical | 8.53 | 7.08 | 8.80 | 7.82 |
| Odd | 2 h | 44 fixed | 7.93 | 6.15 | 8.38 | 7.19 |
| Odd | 2 h | 44 astronomical | 7.71 | 5.87 | 7.37 | 6.00 |
| Odd | 2 h | 46 astronomical | 7.29 | 5.51 | 7.09 | 5.85 |

The alternating-hour tests preserve most of the gain. The test still uses measurements at specific gauges, so the next step is the same comparison on native, spatially resolved model fields with the existing wind and outflow predictors.
