# What does NOAA’s archived Bay forecast actually cover?

Can we compare with an actual San Francisco Bay forecast on its own 48-hour horizon?

## Design

Both October 2024 directory styles were absent from the public NOAA bucket. Check the November and December directory listings for available station forecasts. Use the earliest available 09 UTC forecast in these two months to inspect schema, time units, location and station names only. Do not read levels, currents, residuals or target observations before registering the prediction tests.

For transfer, take the 09 UTC SFBOFS cycle on each day from November 1 through December 15, 2024 when posted. Retain missing files without substitution. Pair only its forecast values at exact hours 1 through 48 with forecasts initialized for the same cycle. Require documented station identity and an explicit spatial support check. Test demeaned tide shape on the common readings per station and cycle because a geoid-to-local-datum conversion may be unavailable. Never use the target mean as a level forecast. Require 40 paired hours per cycle. Station or role mismatches stay in the audit, without a competitor score.

## Evidence and decision

Log source identities and dates. If there are fewer than ten eligible cycles at three stations report the comparison as too sparse. If no matching cycle exists, stop with the audit. Compare the registered control and all transfer candidates. Do not choose a new candidate from the transfer scores. Report 48-hour and common first-day errors, with overlapping and non-overlapping starts, adverse effects and per-station changes.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Simulation cutoffs match the cycle clock, with unverified first arrival of historical measurements. NOAA’s forecast file is cycle-specific. The Sturgeon candidate replays are not archived forecasts. A shape comparison cannot tell who predicted the absolute level better.
