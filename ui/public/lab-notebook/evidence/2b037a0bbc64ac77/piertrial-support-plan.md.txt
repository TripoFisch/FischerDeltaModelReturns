# Can a successful HTTP response represent a missing thermometer?

How much of the predeclared four-pier transfer can be scored without replacing a gauge?

## Design

All four HTTP responses succeeded. The first inventory stopped at the missing metadata field in Alameda 2023. The two 115-byte responses indicate no measurements for Alameda 2023 and San Francisco 2024. The remaining San Francisco 2023 and Alameda 2024 reports have 6,720 six-minute time slots per 28-day view with zero and three blanks respectively. No temperatures were inspected before registration.

Preserve the failed reader and response files. Reproduce that rejection and represent only the explicit no-data responses by wholly missing arrays. Require the original station, time, metadata and flag audit for the other two. No replacement requests, new dates, station substitutions, target interpolation or score rules. Publish source status separately from transport success.

## Evidence and decision

Keep the required four-case support check in force. The partial comparison may assess a mechanism but cannot pass the full transfer. In particular the observed site effect and year effect are now confounded.

## Calendar and protection

Reserve the new May and June pier thermometer readings in 2023 and 2024 until every calculation and selection rule is frozen. No new GEFS data, USGS requests, 2025, C97 or other protected dates. Public water_temperature only, at most four requests, each at most five million bytes and separated by at least five seconds. No retry after a failed response. Replay raw records privately. Use a single CPU and 3 GiB on the local Proxmox guest. Retain all misses and leave all releases unchanged.

## Limits

An explicit no-data reply is evidence that this request could not supply a score. It does not explain whether an instrument, an archive or the publication process caused it.
