# Can the coast supply the missing tide?

## The missing record was a physical problem at the gauge

[NOAA’s San Francisco station notice](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290) records that winter storms deposited sediment around the station. The gauge became unrepresentative of surrounding water, particularly at low tide. NOAA advises against using the affected January–July 2024 measurements. The verified hourly archive now returns no records for January–June in either a single block or six monthly requests. Its first available reading in 2024 is July 25 at 00 UTC.

This affects the whole network if every start requires all seven gauges. The original transfer test uses the archive’s unflagged readings and needs 85% coverage over the preceding 59 days. It qualifies on 27 out of 86 scheduled dates in 2024. **Two of those launches could still use late July in the recent history.** Their data stay in the original analysis to preserve the registered calculation. A separate [conservative outage test](strait-outage-plan.md) masks all of July and removes San Francisco as an input and a target from the six-gauge comparison. This leaves 25 dates with all seven available and 62 with all six remaining gauges available. Separate station starts prevent an outage at Richmond or Port Chicago from blocking the other gauges.

## Preserve the other forecasts

RMSE in centimetres. The six-station average includes Point Reyes and excludes San Francisco. “Site calendar” lets each station launch on its own eligible days. “Calendar overlap” keeps only complete six-station launches. The early period ends on July 31, classified by issue date. The San Francisco row requires that station alone and excludes observations from the entire January–July 2024 interval.

| Year | Panel | Windows per gauge | 15 terms | 56 terms | NOAA | Adjusted NOAA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | Calendar overlap | 66 / 66 / 63 / 66 / 66 / 66 | 8.83 | 7.36 | 14.33 | 7.81 |
| 2023 | Site calendar | 67 / 67 / 63 / 67 / 67 / 67 | 8.84 | 7.38 | 14.39 | 7.85 |
| 2023 | Early | 40 / 40 / 37 / 40 / 40 / 40 | 8.67 | 7.47 | 14.97 | 7.96 |
| 2023 | August onward | 26 / 26 / 26 / 26 / 26 / 26 | 9.05 | 7.17 | 13.24 | 7.56 |
| 2023 | San Francisco alone | 67 | 7.93 | 6.64 | 13.32 | 6.83 |
| 2024 | Calendar overlap | 62 / 62 / 57 / 62 / 62 / 55 | 9.35 | 6.93 | 7.41 | 7.17 |
| 2024 | Site calendar | 86 / 86 / 61 / 86 / 86 / 75 | 9.51 | 7.27 | 8.12 | 7.53 |
| 2024 | Early | 21 / 21 / 16 / 21 / 21 / 18 | 9.65 | 7.64 | 8.10 | 7.92 |
| 2024 | August onward | 41 / 41 / 41 / 41 / 41 / 37 | 9.19 | 6.52 | 7.03 | 6.76 |
| 2024 | San Francisco alone | 29 | 8.94 | 6.35 | 6.79 | 6.54 |

Counts follow Point Reyes, Alameda, Richmond, Redwood City, Martinez and Port Chicago. The six-station test passed the original gain thresholds in both years. [Development details](develop-outage.json), [transfer details](transfer-outage.json). Retain the independent station check. No station was filled from a different gauge.

## A different test of the Bay boundary

[The Bay configuration](../../../regions/sf-bay-delta/bay.toml) notes that the published Bay model has used the Point Reyes measured residual at its open boundary. We therefore exclude Point Reyes from the scores below. Only Point Reyes supplies a recent measured water level to the coastal variants. The 2022 station-specific astronomical fit supplies the known tide at each interior site. The 15-term coastal control adds the same recent three-day Point Reyes residual to every modeled tide. The alternatives use 56 terms and the same procedure, a location-specific response to the coastal residual estimated only in 2022, or a decaying estimate of the latest coastal change.

| Year | Comparison | Coast 15 | Coast 56 | Local slope | Coast drift | No offset | Local gauge | NOAA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | All offshore launches | 11.34 | 10.21 | 10.27 | 10.15 | 14.50 | — | 14.46 |
| 2023 | Same local support | 11.38 | 10.25 | 10.30 | 10.18 | 14.45 | 7.21 | 14.38 |
| 2023 | Without Alameda | 11.57 | 10.47 | 10.53 | 10.40 | 14.64 | 7.32 | 14.84 |
| 2024 | All offshore launches | 10.33 | 8.24 | 7.92 | 8.20 | 8.00 | — | 7.90 |
| 2024 | Same local support | 9.88 | 7.29 | 7.06 | 7.25 | 8.27 | 7.12 | 7.79 |
| 2024 | Without Alameda | 9.93 | 7.44 | 7.20 | 7.39 | 8.37 | 7.25 | 8.02 |

The local slope shrinks the shared coastal anomaly by a factor estimated from 2022 daily windows. It is about 0.89 at San Francisco, 0.84 at Martinez and 0.83 at Port Chicago. At the Gate the annual fit **with only the Point Reyes input** gives the following results over the shared local dates.

| Year | Coast 15 | Coast 56 | Slope | Damped coast | Local gauge | NOAA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | 9.14 | 8.05 | 7.95 | 7.97 | 6.64 | 13.26 |
| 2024 | 8.95 | 6.33 | 6.10 | 6.31 | 6.22 | 6.86 |

The slope beats the local 56-term fit at the Gate in 2024 but loses by more than a centimetre in 2023. It also loses across the broader 2024 coast-only calendar to the raw harmonic. A coastal donor deserves a fallback trial when a local stage is lost. Preserve the valid local setup whenever available.

This is a **boundary signal test**, based on a prior local tide. It does not route water through the inlet or solve the current between shorelines. The [geographic test](shore.md) is one reason to keep the local response separate. [Registration](strait-boundary-plan.md), [development details](develop-boundary.json), [transfer details](transfer-boundary.json).
