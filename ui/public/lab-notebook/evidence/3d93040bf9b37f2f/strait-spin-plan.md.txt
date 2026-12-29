# Is drying of a side channel a startup transient?

When the mapped reach lengths change, do the banks still run dry after a gradual start?

## Design

The original 96-hour control ran dry on September 29, 2023, around six hours after starting. Keep it unchanged. For all routes repeat with the same astronomical forcing but add a 24-hour prelude, smoothly blending from mean water level to the existing tide with a half-cosine weight and ramping in river flow by the same factor. Follow that prelude with exactly the original 96-hour forcing. A second test uses a 48-hour extra prelude. No later observations enter either wave.

Use the extended control, all route lengths alone, San Pablo length alone and both strait profiles with full mapped lengths. Compare equal-duration controls and keep every numerical failure. For the originally failing runs also try a vertically deeper −4 m split by interpolating a breakpoint in the original section geometry without changing its area. Hold 96 hours of warmup in that distinct test.

## Evidence and decision

Use 22 California-input windows, both time steps and the same hydraulic, local station, and archive criteria as the original study. To call an event a starting transient require both ramp variants to survive at unchanged split height, less than 1 mm RMS difference in scored water levels between the warm starts, and no drying or continuity failure. A deeper split alone tests a different physics assumption. Mark one arm missing throughout any band if it fails at one launch.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The original chronology, hydrograph and survey remain fixed. A converged calculation cannot prove a bank is permanently wet. Survey widths can include side pools unavailable to along-channel flow.
