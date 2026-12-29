# Can the coast, Bay and Carquinez be tested on the same clock?

Which water-level and current stations can support a fair forecast comparison from the exposed coast to the head of the Bay?

## Design

Inspect CO-OPS water levels, predicted tides, hourly current vectors, current predictions and station metadata. Cover Point Reyes, San Francisco, Alameda, Richmond, Redwood City, Martinez and Port Chicago, plus every live San Francisco Bay PORTS current meter listed by NOAA. Try both the station catalog and individual metadata. Preserve geographic coordinates, active depth and exact reporting clocks. Do not convert a range bin to a fixed depth without a deployment specification.

Check one published SFBOFS station forecast file for the 09 UTC cycle on October 1, 2024 for schema, units and station identity only. Allow another October 2024 day in ascending order if absent. Inspect coordinates and times but no target readings, residuals or accuracy in 2024. Check the mapped coastline and intersections against the region files. Record source hashes.

## Evidence and decision

Count frequency, finite readings, quality flags, overlaps and missing support. Require an identified station and measurement definition. Treat separate stations on a common pier as different instruments until verified. Keep point and profile, major-axis and vector, level anomaly and absolute stage distinct. A station that fails exact identity may be useful for internal validation but is ineligible for an external win. Report all unavailable gauges and stop at inventory without a skill claim.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Missing values and agency revisions limit historical support. Continuous monitoring in the catalog does not guarantee a usable history.
