# Which historical Alviso temperatures support two real seasonal tests?

Can the two previously examined gauges supply independent autumn and spring targets with the same clocks and quality standards as summer?

## Design

Retrieve only the 00010 water temperature series at USGS 11169750 on the main Alviso Slough and USGS 372525121584701 by the A8 feeder. Request each of two 42-day UTC periods once per station. Limit acquisition to four requests at least 8 seconds apart in the coordinated 12:20–12:45 UTC slot. Stop on quota pressure or an incomplete transfer. Archive raw files privately, with date, count, agency, units, request and SHA-256 receipts.

Before disclosing any temperature, validate the parameter, agency coordinates, direct UTC timestamp, series identity and agency quality flags. Use unique approved unqualified values within 90 seconds of the nearest 15-minute bin. Exclude every duplicate bin and true timestamp crossing the issue. Tabulate missing bins, largest gap, strict versus permissive support and last observation age. No extrapolated observations. Source-side publication, instrument calibration and subsequent corrections remain unknown.

Use launches at 00 UTC on the 15th and 29th of the first month of each window. Require at least 80% of the 14-day lookback, 80% of its last day, last observation at most an hour old and at least 80% of the future 14 days. Require one series, one location within 0.005 degrees of the documented gauge, approved temperatures in Celsius and no ambiguous station. Keep an explicit record for unsupported stations or launch times.

## Evidence and decision

Keep every arrival, exclusion and timestamp diagnostic. A season without eligible observations cannot establish transfer or enter pooled scoring. The observations in one launch’s target can become the next launch’s history only once their true times have passed.

## Calendar and protection

Study-only Sturgeon 2.1.3 research on the user-designated Proxmox guest, one CPU and 3 GiB. The first 42-day window runs 1 November to 13 December 2016 UTC. The second runs 1 March to 12 April 2017 UTC. No new field sites, 2025, 2026 stations, C97, protected dates, anonymous survey substitutions, model files or release changes. The July 2016 and July 2017 results in the earlier study are already known. Here they supply context only. Keep both new seasons sealed until the primary and alternative calculations are registered and frozen. Use November as first transfer and March as a second frozen transfer. Any additional exploration after unsealing must be labeled.

## Limits

Both instruments are on the slough side near the bed. They neither measure pond-interior temperatures nor directly identify exchange through another gate. Two nearby instruments share weather and tidal events.
