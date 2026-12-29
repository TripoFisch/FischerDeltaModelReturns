# Could distant coastal wind change the tide inside San Francisco Bay?

Can a poleward shelf signal improve a pressure-only forecast at the coast and inland?

## Design

Use the previously archived 12 GEFS cases from the first weather test only, with the same UTC issue and information checks. Model the offshore transect from south to north at 35°N 121°W, 36°N 122°W, 37°N 122.5°W and 38°N 123°W. This is a forcing transect. No segment is a new waterway. Project endpoint-mean wind stress onto each segment’s northward tangent after interpolating velocity to the hourly clock. Subtract stress at issue, using zero departure at all earlier times.

Approximate the change in shelf elevation as alongshore stress times segment length divided by 1025 kg/m³, 9.80665 m/s² and a nominal 100 m shelf depth. Lag each term by the distance from its midpoint to the north end divided by 3 m/s, using interpolation without extrapolating future weather. Apply a 12-hour response to the sum, and add the resulting common anomaly to the 24-hour pressure response. A comparison removes travel time across all segments. Another represents the entire reach by the single Point Reyes wind with no lag and uses only the net displacement vector.

## Evidence and decision

Use the pressure experiment’s physical rules, numerical thresholds, original panel and separate site-availability diagnostic. Require improvement over the smoothed pressure forecast itself on the same support in each year. Report the full daily record, all changes and influence of deleting each launch. Compare shelf effects to pressure only, local winds and the original level-only fit. A gain sensitive to sampling or to one launch cannot justify promotion.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Stress balance and a fixed travel speed are deliberately reduced approximations. They do not establish an observed shelf wave, a known propagation time at these sites or a bathymetric survey. Pressure and wind fields share errors.
