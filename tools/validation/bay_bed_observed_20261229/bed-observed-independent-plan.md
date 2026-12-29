# Do separate USGS instruments support the same reversal pattern?

Are the directions of measured depth-dependent reversal stable across agencies, seasons and Suisun Bay channel locations?

## Design

Use the independently archived USGS 15-minute along-channel velocity, range, pressure depth and time arrays, convert fixed Pacific standard time to UTC and reverse the reported downstream sign. Restrict calculations to August 1–28, 2021, January 1–28, 2022 and August 1–28, 2022 UTC. Keep missing stations and periods explicit. Require a positive pressure depth, valid bins and allowance for surface interference.

Use the separate fixed near-bed and upper bands on the conservative wet profile and compare a moving depth-normalized description. Retain both flood and ebb directions, the moment of mean slack and paired sign reversals. Test heading sensitivity by rotating the independent cross-channel component, depth alternatives, and coarser timing when supported. Compare harmonics and all event signs separately. Keep the distinct dates, sites, bin widths and cadences separate from the NOAA results.

## Evidence and decision

Use the same direction and support rules as the NOAA check. Avoid a claim of resolved event ordering at the 15-minute cadence when individual timing brackets overlap. Report unavailable sites and unsupported weeks, differences between tidal directions and any seasonal change. Never combine these field records into an issued forecast score.

## Calendar and protection

Historical measurements only. No issued forecast, released model, geographies or raw data change. Reference ff65dbf725efdc0de619ea33758be256a3dae82b. Reserve 1–28 August 2013 UTC for NOAA SFB1323 Roe Island Channel, SFB1319 Carquinez Strait and SFB1324 Middle Point, and 1–28 September 2019 UTC for NYH1927 Hudson River Entrance. Only the schema of a separate short July 30, 2013 Roe interval was checked before registration. Use the first fourteen days of Roe for method development. Seal all direction and physics choices before scoring the second fourteen days, the other stations and the independent USGS source. The USGS release covers 2021–23. Use only August 2021, January 2022 and August 2022 for the observation-only cross-depth check, subject to archive support and previous holdout exclusions. Do not open protected 2025 or C97 observations or score an operational case. Use a single CPU and at most 2 GiB on the local compute guest. Public outputs contain derived results and receipts only.

## Limits

The reported downstream sign and fixed standard clock need no fitted time shift. ADCP range is relative to the instrument, not a surveyed bed elevation. Do not equate sites from similar names alone.
