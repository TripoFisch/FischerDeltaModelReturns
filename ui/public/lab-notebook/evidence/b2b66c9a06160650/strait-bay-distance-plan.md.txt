# Does the length of the mapped route matter as much as the bed?

Can travel length explain why a routed tide misses the strength and phase observed at Port Chicago?

## Design

Replace all six route lengths while keeping the existing stage-area and roughness values of the extended C100C control. Separately change only the San Pablo passage length, or only the two strait lengths. Keep both tributary reaches unchanged. Compare to the unchanged extended solver.

As a cross-check, combine all six lengths with the two measured Carquinez profiles. Lengths denote the traced channel. An incoming tide may propagate by a shorter or more diffuse path through an open bay.

## Evidence and decision

Use the 12 seasonal forecasts and 10 December SFBOFS starts, public DWR hourly flows on the fixed UTC−8 interpretation, and native solver from the corridor experiment. Retain 96 hours of spinup, Point Reyes offset, 56-term astronomical San Francisco boundary, Port Chicago local MLLW conversion and the original masked support. Keep 900 s and 450 s steps. The rare additional DWR daylight alternative already tested separately does not qualify as a new year. Port Chicago acceptance compares on the same paired timestamps as the earlier solver. No new launches or weather terms.

Require 1% or more improvement in 14-day RMSE and centered shape in each year against the specified parent, no week-two or final-day regression over 5%, positive gain with each launch deleted, no reversal when halving step, and conservation and depth checks in the original solver plan. Keep M2 magnitude and lag, absolute error and bias as independent diagnostics. No promotion before winning against the station fit and checking more seasons. Retain all cases with missing data or numerical failures.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The section widths are estimates from mapped depths. Submerged geometry, channel length and perimeter do not determine the unknown historical roughness or additional storage above the shoreline. These dates have already been used in the corridor study.
