# Can an issued pressure forecast narrow the tide error?

Does an inverse barometer correction from an archived weather issue improve a two-week tide prediction?

## Design

Six fixed starts per year at 09 UTC on April 2, May 8, June 13, July 19, August 24 and September 29 of 2023 and 2024. Each is 36 days after the preceding one, on the original three-day calendar. Use only GEFS c00 initialized at 00 UTC that day. Require complete fields at 12-hour spacing from 0 to 348 hours, recorded last-modified times no later than issue on both index and GRIB, native units plus exact valid and reference times. Use the nearest grid points at 38° N, 123° W (Point Reyes shelf) and 38° N, 122.5° W (Bay). Fetch no other weather targets. If a forecast lacks the required pressure, report no weather correction for that start. If wind support alone fails, keep the independent pressure test. Require at least four complete starts per year and preserve partial records in receipts.

Use 72 hours of earlier observed barometric pressure through 08 UTC at NOAA San Francisco, station 9414290. Require 58 hourly means from preceding six-minute values, each hour supported by at least eight observations. Aggregate backward from the hour named so that a pressure estimate labeled 08 UTC never reaches 08:06. Compare pressure slopes and gauge datum mismatches separately. Archive retrieval times cannot prove real-time availability of prior measurements. No post-issue pressure, wind or stage observation enters the predictor.

Take the primary 56-line level prediction plus its earlier 72-hour residual as the reference. Subtract the pressure departure of the GEFS shelf from the preceding 72-hour observed mean divided by 1025 kg/m³ times 9.80665 m/s². Interpolate the predicted pressure to each target hour. The first alternative applies the same correction to a 24-hour exponential memory of the forecast pressure, initialized at the last measured pressure. The second adds the shelf-to-Bay wind effect to this smoothed response.

Compute a wind tilt along the line from Point Reyes to the Gate and each successive station, with east and north wind interpolated first, pseudo-stress U|U|, air density 1.225 kg/m³, drag 0.0013 and a fixed representative depth 10 m. Integrate the equilibrium slope τ/(ρgH) along the line. Subtract the issue-time modeled tilt to avoid double-counting the initial setup. Relax the differential tilt over 12 hours. Apply no tilt at the donor station. Use this only as a stress test of shared coastal forcing, without claiming that the line crosses wet water throughout.

## Evidence and decision

Use all seven gauges at matched UTC hours. Report 1–48 h, 49–168 h, 169–336 h, 313–336 h and whole-window paired RMSE, MAE, bias, comparison to the raw harmonic and each site’s changes. Require at least 1% mean RMSE gain over the 56-line parent on whole and second week in both years, no increase in first 48 h or day 14, no site degradation over 5%, and no single launch necessary for the full-period benefit. All results remain developmental. No adoption from the small set.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

An equilibrium surface and a straight-line wind fetch are deliberately simple assumptions. The forecast may be spatially too coarse and the measured atmosphere is a station, not the open shelf. GEFS control is a meteorological input, not a rival water-level forecast.
