# Can an issued pressure forecast narrow the tide error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-weather-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Forecast pressure helped on several days, but only one of the six 2024 starts qualified at all seven water-level stations.

## Question

Does an inverse barometer correction from an archived weather issue improve a two-week tide prediction?

## Method

Six fixed starts per year at 09 UTC on April 2, May 8, June 13, July 19, August 24 and September 29 of 2023 and 2024. Each is 36 days after the preceding one, on the original three-day calendar. Use only GEFS c00 initialized at 00 UTC that day. Require complete fields at 12-hour spacing from 0 to 348 hours, recorded last-modified times no later than issue on both index and GRIB, native units plus exact valid and reference times. Use the nearest grid points at 38° N, 123° W (Point Reyes shelf) and 38° N, 122.5° W (Bay). Fetch no other weather targets. If a forecast lacks the required pressure, report no weather correction for that start. If wind support alone fails, keep the independent pressure test. Require at least four complete starts per year and preserve partial records in receipts.

Use 72 hours of earlier observed barometric pressure through 08 UTC at NOAA San Francisco, station 9414290. Require 58 hourly means from preceding six-minute values, each hour supported by at least eight observations. Aggregate backward from the hour named so that a pressure estimate labeled 08 UTC never reaches 08:06. Compare pressure slopes and gauge datum mismatches separately. Archive retrieval times cannot prove real-time availability of prior measurements. No post-issue pressure, wind or stage observation enters the predictor.

Take the primary 56-line level prediction plus its earlier 72-hour residual as the reference. Subtract the pressure departure of the GEFS shelf from the preceding 72-hour observed mean divided by 1025 kg/m³ times 9.80665 m/s². Interpolate the predicted pressure to each target hour. The first alternative applies the same correction to a 24-hour exponential memory of the forecast pressure, initialized at the last measured pressure. The second adds the shelf-to-Bay wind effect to this smoothed response.

Compute a wind tilt along the line from Point Reyes to the Gate and each successive station, with east and north wind interpolated first, pseudo-stress U|U|, air density 1.225 kg/m³, drag 0.0013 and a fixed representative depth 10 m. Integrate the equilibrium slope τ/(ρgH) along the line. Subtract the issue-time modeled tilt to avoid double-counting the initial setup. Relax the differential tilt over 12 hours. Apply no tilt at the donor station. Use this only as a stress test of shared coastal forcing, without claiming that the line crosses wet water throughout.

## Measured

Use all seven gauges at matched UTC hours. Report 1–48 h, 49–168 h, 169–336 h, 313–336 h and whole-window paired RMSE, MAE, bias, comparison to the raw harmonic and each site’s changes. Require at least 1% mean RMSE gain over the 56-line parent on whole and second week in both years, no increase in first 48 h or day 14, no site degradation over 5%, and no single launch necessary for the full-period benefit. All results remain developmental. No adoption from the small set.

## Results

The 00 UTC weather archive supported every 09 UTC start in both years. Each of the 12 forecast series contained the required pressure and winds through hour 348.

With the sediment-affected San Francisco level station excluded in both years, the 24-hour pressure response reduced 14-day error from 8.41 to 7.16 cm in 2023 and from 7.86 to 6.52 cm in 2024. A Bay wind adjustment gave 7.50 and 6.62 cm.

Only September 29, 2024 had usable input histories at all seven gauges. On the remaining six, omitting April 2 reversed the average gain in 2024.

## Physics

The ocean surface can respond slowly to a pressure change. The straight-line approximation to wind setup brought no extra gain.

## Prediction

The first sample depends too strongly on one weather episode. The seven-gauge requirement failed.

## Decision

Preserve the original calendar and test each station on its own valid dates.

## Limitations

An equilibrium surface and a straight-line wind fetch are deliberately simple assumptions. The forecast may be spatially too coarse and the measured atmosphere is a station, not the open shelf. GEFS control is a meteorological input, not a rival water-level forecast.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the original calendar and test each station on its own valid dates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-weather-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-weather-20261229.json)
