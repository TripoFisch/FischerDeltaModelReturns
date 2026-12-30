# Can six dated GFS runs supply the Delta heat balance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-forecast-20261230.html) · Weather and runoff · 2026-12-30 · completed

Six dated runs supply 672 three-hour weather points through day fourteen, with no observations used in the driver.

## Question

Can a compact extraction provide actual GFS forecasts at the central Delta weather cell across the open issues?

## Method

Use the fixed GFS runs selected by the availability test. Request the single-run archive from Open-Meteo for GFS global only. Require matching cycle, pre-origin NOAA source support and explicit units. Use the geographic centre of MTR 116,114 and the nearest GFS grid location with elevation correction disabled. Independently request small byte ranges from the same NOAA GRIB2 runs to verify provenance at an early and late lead. Reject stitched or analysis streams. If the extraction service cannot supply or corroborate a field, evaluate direct NOAA messages on a smaller fixed schedule with the exact field metadata.

## Measured

Report location, cadence, units, missing support, collection timestamps, source clock, issue and validity for air temperature, dew point, surface wind and total cloud. Check each against a raw message where feasible. Prefer six-hourly or better. Pressure stays separate. Check air temperature agreement within 0.3 degree Celsius after rounding. Flag derived fields and unverified transformations separately.

## Results

Each run contains 112 points. Five cover hours 1 through 334 after issue. The final run covers hours 3 through 336. No missing endpoints were filled.

The first pressure-grid comparison missed by over 2 °C. The Gaussian surface grid matched the coordinates. All twelve early and late air temperature checks on this grid agreed within 0.071 °C, passing the 0.3 °C test.

At two component checks, wind speed agreed within 0.04 m/s and dew point within 0.16 °C. Cloud required a separate interval check.

## Physics

The pressure and native surface grids sample different locations. Humidity, wind and air temperature influence evaporation and heat exchange.

## Prediction

Historical weather experiment only. No issued Sturgeon water forecast comparison or score change.

## Decision

Retain the private driver for separate heat tests. Require further interval checks for cloud cover.

## Limitations

The served location is about 4.4 km from the requested centre. The processed values were retrieved later. Only selected GRIB fields were independently decoded.

This diagnostic uses only the six opened issues. No protected observations were opened.

## Reproduction

Run the public extraction sequence in the replay guide. Check both source grids, sampled components, clocks and the final driver hash.

The replay guide lists source URLs and commands. The verification receipt covers ten reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-forecast-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-forecast-20261230.json)
