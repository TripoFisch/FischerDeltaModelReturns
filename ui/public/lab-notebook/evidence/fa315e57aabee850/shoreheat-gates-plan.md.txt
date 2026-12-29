# Are six-minute pier temperatures usable as an independent check?

Can two coastal water thermometers independently test a tidal-slough temperature method on the same calendar, without time-shift leakage?

## Design

Use only the San Francisco and Alameda NOAA CO-OPS water_temperature series at 9414290 and 9414750. The [San Francisco location](https://www.tidesandcurrents.noaa.gov/stationhome.html?id=9414290) is exposed to tidal exchange near the Golden Gate. The [Alameda benchmark sheet](https://tidesandcurrents.noaa.gov/benchmarks/9414750.html) describes a waterfront pier setting. These differ from the Alviso near-bed stations. Verify returned station positions within 0.01 degrees of the published coordinates. Do not infer historical probe depth from a current listing.

Request two 21-day windows at each station starting 1 November 2016 and two starting 1 March 2017, ending before 00 UTC 13 December and 12 April. Eight public requests total, five seconds apart, 5,000,000 bytes maximum each, no redirects or rate retries. Raw files stay private. Require distinct records in UTC, metric degrees Celsius. Drop all duplicates and nonzero or unknown [temperature flags](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html) in primary. Report all conflicts, blanks and offsets. Do not assume a flag-free point is accurate.

Take temperatures at minute 00, 12, 30 and 42, earlier ties for a quarter-hour series, using actual timestamps in harmonic regression. Test minutes 00, 18, 30 and 48 as a different sampling clock. Keep snapped times, all six-minute records and inclusive flags as sensitivities. No interpolation of a target. Apply the same 80% support rules for lookback, last day and target plus a one-hour maximum observation age. Keep site summaries and event summaries separate.

## Evidence and decision

Collect and check inventory only until predictors and scoring scripts are frozen. Withhold a station or date if support fails. Preserve exclusions, later data revisions unknown, and report numerical rather than confidence claims from four common-weather events.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

Eight matched point and time combinations share weather and coastline. Archive availability does not establish an operational reading time. Sensor depth, fouling and horizontal thermal gradients are uncertain.
