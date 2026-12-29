# Is a forecast’s final level anomaly useful after its last hour?

Can SFBOFS guide the Bay extension beyond hour 48 without using any later measurement?

## Design

Clearly separate the archived-cycle test from historical emulation of availability. Keep the 16 available 09 UTC forecast files and require an identical timestamp and station name. Check first-file and subsequent coordinates, epoch and finite levels. Keep the 500 m nominal and fully wet station panels. Use the same 2022 56-line astronomical tide and the unmodified 72-hour local pre-issue offset. Use the published time stamp of the SFBOFS file as a receipt check and report any forecasts posted after analysis time.

Use only changes in the published level relative to the cycle’s own zero hour because the absolute forecast datum is uncertain. Subtract the astronomical change for that station. Add the mean of the last 25 hourly change differences to the historical level prediction after hour 48. Alternative one relaxes that adjustment over 36 hours instead of carrying it indefinitely. Alternative two differences the final and first 12 hours’ mean anomalies, ignoring the zero hour entirely, then relaxes this difference over 36 hours. Never recenter the offset using target readings.

Score only the extension beyond 48 hours. Show separate RMSE, centered RMSE, MAE and bias on hours 49–168, 169–336, 313–336 and the whole extension. Show zero handoff and the existing isolated 15-term extension as controls. Keep a separate first-of-each-15-day subset with no overlap. All earlier candidate choices remain unchanged.

## Evidence and decision

Require at least ten cycles, no station errors worse by over 5% in any band, a 1% extension and second-week gain, no last-day regression, and a positive non-overlapping result versus the unchanged 56-line method on both geographic panels. A handoff cannot claim better forecast performance on the hours it reuses. Keep it diagnostic until a second independent season is tested.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Archive coverage is sparse, launches overlap and the coefficient fit uses measured tide series rather than hydrodynamic model fields. This study cannot establish an operational issue-time improvement.
