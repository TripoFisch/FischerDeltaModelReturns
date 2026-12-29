# Does weather help away from the April pressure swing?

Can a pressure forecast improve both weeks on a calendar with every launch shifted, while preserving accuracy on individual shores?

## Design

The original six-station improvement in 2024 depended on the April 2 start. Preserve it in the first test and repeat on the following unsampled launches of the original calendar. Shift all six dates 18 days forward in each year to April 20, May 26, July 1, August 6, September 11 and October 17. Add November 22, 2024 alone as the next 36-day step. These dates have no forecast-hour overlap with the original pressure study. They have been used in the astronomical tide analysis, so this is a mechanism check.

Follow the original GEFS field, UTC cutoff, interpolation, support and water-level plan for pressure. Use only the shelf grid pressure and the Bay grid pressure on the recorded 00 UTC forecast, at 12-hour spacing through hour 348. Retain the 24-hour response initialized from measured barometric pressure and the immediate response.

Two separate physical alternatives start the pressure anomaly at zero and subtract model pressure at launch, relaxing for 24 hours from a zero pressure difference. This tests reliance on absolute pressure and weather-station height. The second alternative keeps the actual measured pressure anchor, adds a local atmospheric head slope by blending pressure linearly from the shelf to the Bay according to station distance from Point Reyes, and uses the same 24-hour response. The pressure field spans only two points. Cap the linear weight at 1 at and beyond the distance between them.

## Evidence and decision

First check the complete six-station overlap and the original seven-gauge requirement. Also report every independently available site with four eligible starts. Apply all earlier weather thresholds separately to the new dates and to both calendars together. For the primary 24-hour method report 14-day, daily, subperiod and per-shore errors, with each launch removed in turn. Never replace an absent launch. Report the raw NOAA harmonic prediction on precisely the same measurement times. No selection from this analysis.

Check whether pressure level or slope differs between the observing post and forecast support. Record coastal and Bay pressure at the meteorological initialization time 00 UTC against the preceding six-minute hourly mean, and the modeled 00–08 UTC change against measured change. This test admits no observed pressure after 08 UTC. Any future operational test needs source-vintage proof.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

An inverse barometer approximation neglects shelf waves, wind and local runup. A shifted seasonal sample has no value as a test on unseen gauge errors. No protected period is opened.
