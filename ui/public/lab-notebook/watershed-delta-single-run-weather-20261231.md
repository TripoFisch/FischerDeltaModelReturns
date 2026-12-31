# What if the Delta knows the approaching pressure system?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-single-run-weather-20261231.html) · Weather-driven Delta boundary · 2026-12-31 · completed

Giving Martinez a single earlier ECMWF pressure forecast lowered mean 14-day water-level error from 11.07 to 10.38 cm in the separate 2025 test and from 9.17 to 8.09 cm in early 2026. It also helped at the other three gauges. A GFS substitution was mixed.

## Question

Does a real advance estimate of pressure outperform carrying the last pressure anomaly forward?

## Method

Hold out 2025 at Martinez using all twelve starts on the first day of each month at 12 UTC, each for 14 days. Use the seven-day fitted astronomical tide and the same original one-day blend. Collect CDEC event station MRZ sensor 1 as both JSON and CSV. Reject flagged, duplicate, unsupported, conflicting, ambiguous clock and 12-hour repeated records. Use actual NOAA 9415102 astronomical predictions and pressure observations only up to each cutoff. Keep future measured pressure solely for checking the weather forecast.

Keep all 22 previously examined starts and companion gauges in a separate 2026 transfer panel. Reuse the original sealed forecasts and their source checks. Require 80% distinct occupied hours and valid cutoff values. Use only official hourly pressure runs with explicit initialization dates from Open-Meteo Single Runs, without later updates, analysis splices or blends. Use ECMWF IFS as primary. Add GFS from April 2 2026 as an independent weather-source sensitivity. Request the most recent 00 or 12 UTC start at least twelve hours before issue. Require a full horizon and a meaningful grid point within 40 km.

Prescribe the inverse-barometer height from forecast mean sea-level pressure minus the preceding seven-day observed mean. Divide the negative pressure anomaly in pascals by 1025 kg/m³ and 9.80665 m/s². Subtract the initial correction with the same one-day blend so the predicted level starts at the measured one. Keep the datum, tidal fit, initial conditions, floor convention and other forcings unchanged.

Test the direct response first, then two alternatives without fitting coefficients. One allows a six-hour exponential water response to each new forecast pressure, roughly half the dominant semidiurnal period. The second uses the direct response for seven days and tapers it to zero through the second week. Compare separately against the decaying measured pressure method where supported.

Freeze each issue and verify the result after removing every later observation from the inputs. Score all 14 days, first day, first week and second week using the earlier paired protocol. Report pressure forecast accuracy against independent measured pressure separately. Check forecast-range and timing metadata. Archived cycles may include retrospective weather runs and do not prove real-time delivery.

The primary arm needs at least nine supported 2025 starts, a majority of them improved, lower mean full RMS at Martinez in both years, and at least two of three comparison gauges better during the earlier 2026 panel. Require first-day Martinez damage no greater than five percent. Keep the six already examined late-year starts separate. Replay any supported primary November 19 forecast and report six southern stages and Sugar Cut discharge against the earlier forcing. Secondary successes can nominate a new test only. No treatment here changes the competitor’s forcing.

## Measured

Forecast pressure, water-level error across a protected earlier year and separate regional panel, local propagation at six stations and Sugar Cut flow.

## Results

Across ten supported 2025 Martinez starts, direct pressure improved six. Water-level RMS fell from 9.22 to 8.14 cm in the first week and from 12.39 to 11.91 cm in the second. June lacked a valid cutoff and December pressure was unavailable.

On the sixteen early 2026 Martinez periods, twelve improved. The full error fell from 9.17 to 8.09 cm. Port Chicago fell from 9.01 to 8.33, Richmond from 7.51 to 6.82 and San Francisco from 6.80 to 6.06 cm. The six-hour response was promising but secondary.

The GFS check on nine earlier dates improved Martinez and Port Chicago but worsened Richmond and San Francisco. Do not substitute providers. On nine earlier-year issues with sufficient later pressure, actual forecast pressure missed by 3.30 hPa versus 4.73 for holding the earlier reading.

On the November 19 challenge, the direct arm reduced mean southern stage RMS from 1.041 to 0.946 ft and Sugar Cut flow RMS from 201.43 to 197.37 cubic feet per second. Stage and flow remained early by 64.1 and 80.8 minutes. Every water state matched the original through issue.

## Physics

A slowly moving weather system raises and lowers coastal water levels. Pressure changes the equilibrium height, while storage and water motion delay the adjustment. A tide fit to earlier measured water has already absorbed some of the atmospheric effect. Adding a second full correction would count that effect twice.

## Prediction

Pressure from a single earlier weather run should explain some background water-level error, especially at coastal stations. A short adjustment time could outperform instantaneous response where storage buffers the change. Neither mechanism corrects channel tide phase by design.

## Decision

The direct pressure response clears the registered screen for a fresh prospective test. Keep the six-hour response separate, retain the original control and score newly sealed issues. Never switch providers silently.

## Limitations

An archived initialization can be a reforecast and actual publication latency is uncertain. NOAA astronomy can be reissued. A weather-only boundary change makes the forcing unlike the comparison model. The tests remain retrospective.

## Reproduction

Use the 97 linked archive receipts and earlier pressure controls. Verify all 152 sealed forecasts without later observations before scoring. Preserve differences in weather-provider support and receipt time.

## Record history

- 2026-12-31 · Registered twelve fresh starts, fixed pressure formulas, transfer and hydraulic screens after resolving supported API models on unrelated dates.
- 2026-12-31 · Collected and verified fixed provider initializations, retained the December pressure service’s no-data response, locked the cases, removed future inputs, repeated the predictions and ran all three southern hydraulic trials.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-single-run-weather-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-single-run-weather-20261231.json)
