# Do individual bends improve tide propagation when their widths vary along the channel?

Can we keep a narrow deep throat beside wider slower sections instead of averaging them into one geometry?

## Design

Use the seven surveyed widths in order in west and east Carquinez. Populate 15 sections at 14 equal intervals so that every odd-indexed section coincides with its actual transect. At internal even locations average the neighboring depth distributions. Retain the nearest measured profile at each endpoint. Preserve the original Manning coefficients and all other reaches.

Run the comparison with original strait lengths and again with all six mapped lengths. Use the 24-hour smooth prelude for the whole comparison. Compare each to its corresponding reach-averaged profile. An additional equal-resolution reference keeps the entire strait at a single profile. Test the western and eastern measured sections separately. Retain the extended earlier bank calculation outside the strait.

## Evidence and decision

Use the 12 seasonal forecasts and 10 December SFBOFS starts, public DWR hourly flows on the fixed UTC−8 interpretation, and native solver from the corridor experiment. Retain 96 hours of spinup, Point Reyes offset, 56-term astronomical San Francisco boundary, Port Chicago local MLLW conversion and the original masked support. Keep 900 s and 450 s steps. The rare additional DWR daylight alternative already tested separately does not qualify as a new year. Port Chicago acceptance compares on the same paired timestamps as the earlier solver. No new launches or weather terms.

Require 1% or more improvement in 14-day RMSE and centered shape in each year against the specified parent, no week-two or final-day regression over 5%, positive gain with each launch deleted, no reversal when halving step, and conservation and depth checks in the original solver plan. Keep M2 magnitude and lag, absolute error and bias as independent diagnostics. No promotion before winning against the station fit and checking more seasons. Retain all cases with missing data or numerical failures.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The original chronology, hydrograph and survey remain fixed. A converged calculation cannot prove a bank is permanently wet. Survey widths can include side pools unavailable to along-channel flow.
