# Was the gridded weather actually available at both piers?

Can we evaluate an air-driven temperature forecast without later weather or inland proxies?

## Design

Use only previously obtained GEFSv12 2 m temperature global control fields staged for 26 May and 9 June 2023 and 2024. Recheck approved source receipts, product and units, reference issue, validity epoch, modification times and exact coordinates. Accept operational fields only if both the index and data file report Last-Modified no later than 06 UTC of each calendar date. Each original issue is the preceding 12 UTC, 18 h earlier. Keep all raw evidence outside Git.

Re-extract bilinear and nearest spatial cells at San Francisco 9414290 and Alameda 9414750 using the earlier published locations. Verify all corners and reproduce the earlier Delta field-point check. Stop before any new water request if geometry fails, if a required date is unavailable or if any forecast period needs a new weather source.

These holdings contain three of four six-hour samples each day. Use hours 18 through 354 of each GEFS run for the 336-hour forecast, with a 12-hour maximum gap. Compare straight-line temporal interpolation with shape-preserving cubic and daily harmonic completion of the missing 12 UTC air temperatures. Retain all reconstructed versus actual counts. Compare nearest spatial cell and six-hour first sample held back to launch. No interpolation of water targets.

## Evidence and decision

Require 14 days of continuous cover per period with the first source time exactly at release and the last time exactly at the next fortnight boundary. All station coordinates must be bracketed by the forecast field. Any failed clock or level check remains unsupported.

## Calendar and protection

Reserve the new May and June pier thermometer readings in 2023 and 2024 until every calculation and selection rule is frozen. No new GEFS data, USGS requests, 2025, C97 or other protected dates. Public water_temperature only, at most four requests, each at most five million bytes and separated by at least five seconds. No retry after a failed response. Replay raw records privately. Use a single CPU and 3 GiB on the local Proxmox guest. Retain all misses and leave all releases unchanged.

## Limits

An archive timestamp is evidence about publication time. It does not prove the provider delivered any given local forecast, or that station reports or subsequent quality flags were then available.
