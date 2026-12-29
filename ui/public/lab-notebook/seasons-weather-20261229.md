# Is a matched autumn and spring air reforecast available?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-weather-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

The original 16-day product supplied November weather but could not cover March.

## Question

Can the earlier retrospective weather sensitivity be repeated on exactly the new two-week water intervals?

## Method

For the four launch dates retrieve NOAA GEFSv12 retrospective control-member 2 m air temperature at UTC hour zero from the public archive. Use only Days 1–10 and 10–16, two files per launch with 3 seconds or more between requests. Limit the entire retrieval to 350 MB. Preserve unavailable files and stop on rate limitations. Verify the URL, SHA-256, bytes, source date and modification date.

Retain only temperature fields at 2 m in Celsius. Require exact origin timestamps, monotone distinct valid hours, valid times equal to issue plus lead, control member, geographic grid, no missing nearby pixels and no interval longer than six hours to lead 336. Use the earlier spatial rule, center-based bilinear values at the documented station coordinates. Keep nearest-cell values. Use the first file where both supply a transition point and retain the difference at the day-ten handoff.

Use no observed future weather and no gauge data to fill a missing weather interval. Compare a 6-hour common cadence against the original forecast steps. The historical origins label reforecasts made afterward. Separate all weather-assisted claims from station-only forecasts.

## Measured

Require full support and matching units, provenance and clocks before including any weather-derived value. Preserve any date with missing weather for station-only scoring.

## Results

Both autumn forecasts had 96 distinct lead times through hour 336. Data were archived well after issue time.

The 15 March Days 1–10 product returned 80 lead times. Its Days 10–16 counterpart returned HTTP 404. The collector stopped and never requested March 29.

The original comparison used 179,502,972 bytes. All four water forecasts retained their own station-only controls.

## Physics

Temperatures are GEFS retrospective control fields at 2 m above the surface. They are external forcing and are distinct from measured near-bed water.

## Prediction

Only the two November issues support a weather-assisted result in the original test.

## Decision

Leave both original March forecasts without weather. Register the Wednesday product as a separate follow-up.

## Limitations

An archive control member generated later cannot demonstrate the skill or latency of a live issued forecast. The spatial grid cannot resolve either shoreline or individual sluices.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Leave both original March forecasts without weather. Register the Wednesday product as a separate follow-up.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-weather-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-weather-20261229.json)
