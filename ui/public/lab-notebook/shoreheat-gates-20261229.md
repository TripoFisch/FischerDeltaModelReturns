# Are six-minute pier temperatures usable as an independent check?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-gates-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

Both NOAA piers supplied usable observations at every registered launch.

## Question

Can two coastal water thermometers independently test a tidal-slough temperature method on the same calendar, without time-shift leakage?

## Method

Use only the San Francisco and Alameda NOAA CO-OPS water_temperature series at 9414290 and 9414750. The [San Francisco location](https://www.tidesandcurrents.noaa.gov/stationhome.html?id=9414290) is exposed to tidal exchange near the Golden Gate. The [Alameda benchmark sheet](https://tidesandcurrents.noaa.gov/benchmarks/9414750.html) describes a waterfront pier setting. These differ from the Alviso near-bed stations. Verify returned station positions within 0.01 degrees of the published coordinates. Do not infer historical probe depth from a current listing.

Request two 21-day windows at each station starting 1 November 2016 and two starting 1 March 2017, ending before 00 UTC 13 December and 12 April. Eight public requests total, five seconds apart, 5,000,000 bytes maximum each, no redirects or rate retries. Raw files stay private. Require distinct records in UTC, metric degrees Celsius. Drop all duplicates and nonzero or unknown [temperature flags](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html) in primary. Report all conflicts, blanks and offsets. Do not assume a flag-free point is accurate.

Take temperatures at minute 00, 12, 30 and 42, earlier ties for a quarter-hour series, using actual timestamps in harmonic regression. Test minutes 00, 18, 30 and 48 as a different sampling clock. Keep snapped times, all six-minute records and inclusive flags as sensitivities. No interpolation of a target. Apply the same 80% support rules for lookback, last day and target plus a one-hour maximum observation age. Keep site summaries and event summaries separate.

## Measured

Collect and check inventory only until predictors and scoring scripts are frozen. Withhold a station or date if support fails. Preserve exclusions, later data revisions unknown, and report numerical rather than confidence claims from four common-weather events.

## Results

Eight public CO-OPS files gave 40,320 scheduled six-minute bins. The 442 nonzero flag records were all blank. No duplicate timestamp was accepted.

The primary transfer retained 10,593 quarter-hour bins. Repeating it at full six-minute cadence retained 26,464 temperatures.

The preselected physical candidate's error was 0.990°C on primary times, 0.989°C on all available six-minute times and 0.989°C with later sampling ties.

## Physics

Matched sampling and flag checks reduce timing ambiguity. They do not identify sensor drift, temperature at another depth or historical publication delay.

## Prediction

The two gauges supported retrospective transfer at the exact tested times.

## Decision

Keep the station-specific and common-issue comparisons separate.

## Limitations

Eight matched point and time combinations share weather and coastline. Archive availability does not establish an operational reading time. Sensor depth, fouling and horizontal thermal gradients are uncertain.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the station-specific and common-issue comparisons separate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-gates-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-gates-20261229.json)
