# Are forecast points connected to the same water as the gauges?

Which gauges and model cells share mapped open water, and which flats could fill and drain near a tide station?

## Design

Inspect a NASA San Pablo Bay satellite image for the strait, shoals and branch mouths. Compute local shoreline support from the registered Bay display water footprint, the state shoreline atlas and the mapped 3DEP tidal storage table. Use WGS84 to UTM zone 10N. Keep every original location. Check station metadata for NOAA’s current meters and tide gauges against named forecast cells and the mapped shore. Use only geographic coordinates in the first archived forecast file. Record the nearest mapped wet support at each point and the fraction of the straight segment crossing dry mapped space.

For the hydrographic comparison use explicitly named water stations within 500 m of that meter and show the stricter subset with a fully wet connecting segment separately. Half a kilometre matches the region’s marsh mouth radius, not an assurance of equal water level. Never treat straight-line distance or a common place name as a current-depth match.

## Evidence and decision

Retain station latitudes and longitudes, displacement and dry-path counts, high and low water storage volumes per contributing gauge and published datum comparison. Stop before making skill claims. If an offset differs from the regional datum by more than 1 cm, report it and withhold that station’s storage operator.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

Display outlines are geographic context. They cannot certify channel depth at a float, a wet/dry transition, or acoustic beam range.
