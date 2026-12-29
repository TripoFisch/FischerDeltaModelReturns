# Does the existing depth atlas cover the Bay channel survey?

Can the previously archived regional elevation surface support measured sections if the NOAA grid request fails?

## Design

NOAA’s subset request timed out and returned a server error on retry. Retain those missing inputs. The previous campaign’s data catalog identifies survey.pmtiles by SHA-256. Verify its identity, use the existing Terrarium elevation decoder at zoom 14, compare the 10 m DWR raster where it overlaps, and treat zero-coded terrain as missing rather than a known zero elevation. Use only the projection and mask of the published survey archive. No access to old target runs or tide scores.

Apply the same geographic audit as the first section plan. Before using numerical hydraulic forecasts publish the measured section inventory with support, length, bed, width, area and contiguous water checks. Model forecast follow-ups must register separate tests on the unchanged calendar.

## Evidence and decision

Check for shallow pond crossings, disconnected sea cells or masked data using the mapped regional water polygons. Include both bank geometry and the retained depth profile where supported. Distinguish effects that arise from the atlas coverage from true terrain evidence. A shoreline mask cannot support a new connection on its own.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The atlas combines surveys of different vintages and sources. DWR is also one contributor to that atlas, so the two surfaces are not independent. Masked intertidal topography above the sampled water surface cannot be recovered from image values.
