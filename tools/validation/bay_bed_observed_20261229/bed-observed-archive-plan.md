# What do the archived current profilers actually measure?

Are the Bay, Hudson and USGS profiles compatible with a measured near-bed versus upper-column reversal test?

## Design

Use NOAA CO-OPS observed currents at all bins with GMT and metric units, checked against a brief English-unit response for speed conversion, deployment direction, depth and six-minute sample spacing. Retain unavailable samples. Stop on a rate limit. Preserve hashes, request times and identifiers without distributing raw files.

Independently obtain USGS ScienceBase 10.5066/P14QSDXY and its metadata. Check publisher MD5 and byte count. Identify site labels, file structure, sign, time, wet support and missing codes. Treat the instrument range as height above the current profiler. Test regularity separately from missing readings.

## Evidence and decision

Require known site, deployment coverage and clock, upward orientation, enough wet bins to identify independent upper and lower layers and an unambiguous signed along-channel velocity. Require at least 80% valid matched timestamps in each reported 14-day block, flag shorter or weaker support, and retain the coverage audit even if a study cannot run.

## Calendar and protection

Historical measurements only. No issued forecast, released model, geographies or raw data change. Reference ff65dbf725efdc0de619ea33758be256a3dae82b. Reserve 1–28 August 2013 UTC for NOAA SFB1323 Roe Island Channel, SFB1319 Carquinez Strait and SFB1324 Middle Point, and 1–28 September 2019 UTC for NYH1927 Hudson River Entrance. Only the schema of a separate short July 30, 2013 Roe interval was checked before registration. Use the first fourteen days of Roe for method development. Seal all direction and physics choices before scoring the second fourteen days, the other stations and the independent USGS source. The USGS release covers 2021–23. Use only August 2021, January 2022 and August 2022 for the observation-only cross-depth check, subject to archive support and previous holdout exclusions. Do not open protected 2025 or C97 observations or score an operational case. Use a single CPU and at most 2 GiB on the local compute guest. Public outputs contain derived results and receipts only.

## Limits

Quality flags, a known nominal clock and a regular array do not prove the meter is correct. Zero current must remain distinguishable from absent data. Profiles are single locations, not river discharges.
