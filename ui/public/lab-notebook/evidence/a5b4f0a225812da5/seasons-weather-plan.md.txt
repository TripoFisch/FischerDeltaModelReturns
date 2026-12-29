# Is a matched autumn and spring air reforecast available?

Can the earlier retrospective weather sensitivity be repeated on exactly the new two-week water intervals?

## Design

For the four launch dates retrieve NOAA GEFSv12 retrospective control-member 2 m air temperature at UTC hour zero from the public archive. Use only Days 1–10 and 10–16, two files per launch with 3 seconds or more between requests. Limit the entire retrieval to 350 MB. Preserve unavailable files and stop on rate limitations. Verify the URL, SHA-256, bytes, source date and modification date.

Retain only temperature fields at 2 m in Celsius. Require exact origin timestamps, monotone distinct valid hours, valid times equal to issue plus lead, control member, geographic grid, no missing nearby pixels and no interval longer than six hours to lead 336. Use the earlier spatial rule, center-based bilinear values at the documented station coordinates. Keep nearest-cell values. Use the first file where both supply a transition point and retain the difference at the day-ten handoff.

Use no observed future weather and no gauge data to fill a missing weather interval. Compare a 6-hour common cadence against the original forecast steps. The historical origins label reforecasts made afterward. Separate all weather-assisted claims from station-only forecasts.

## Evidence and decision

Require full support and matching units, provenance and clocks before including any weather-derived value. Preserve any date with missing weather for station-only scoring.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

An archive control member generated later cannot demonstrate the skill or latency of a live issued forecast. The spatial grid cannot resolve either shoreline or individual sluices.
