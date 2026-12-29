# Which historical Alviso temperatures support two real seasonal tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-records-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

Both near-bed thermometers supported every launch in both seasons.

## Question

Can the two previously examined gauges supply independent autumn and spring targets with the same clocks and quality standards as summer?

## Method

Retrieve only the 00010 water temperature series at USGS 11169750 on the main Alviso Slough and USGS 372525121584701 by the A8 feeder. Request each of two 42-day UTC periods once per station. Limit acquisition to four requests at least 8 seconds apart in the coordinated 12:20–12:45 UTC slot. Stop on quota pressure or an incomplete transfer. Archive raw files privately, with date, count, agency, units, request and SHA-256 receipts.

Before disclosing any temperature, validate the parameter, agency coordinates, direct UTC timestamp, series identity and agency quality flags. Use unique approved unqualified values within 90 seconds of the nearest 15-minute bin. Exclude every duplicate bin and true timestamp crossing the issue. Tabulate missing bins, largest gap, strict versus permissive support and last observation age. No extrapolated observations. Source-side publication, instrument calibration and subsequent corrections remain unknown.

Use launches at 00 UTC on the 15th and 29th of the first month of each window. Require at least 80% of the 14-day lookback, 80% of its last day, last observation at most an hour old and at least 80% of the future 14 days. Require one series, one location within 0.005 degrees of the documented gauge, approved temperatures in Celsius and no ambiguous station. Keep an explicit record for unsupported stations or launch times.

## Measured

Keep every arrival, exclusion and timestamp diagnostic. A season without eligible observations cannot establish transfer or enter pooled scoring. The observations in one launch’s target can become the next launch’s history only once their true times have passed.

## Results

The four USGS responses contained 4,016 and 4,018 rows in autumn, then 4,011 and 4,007 in spring, including the final boundary record in each. Each station had one series and one reported position.

No duplicated or shifted quarter hours appeared. All accepted values were marked approved without qualifiers. The final prelaunch measurement was 900 seconds old in all eight windows.

We scored 5,344 autumn and 5,355 spring readings without filling omitted times.

## Physics

These are measurements on the slough side of the A8 complex. Neither is a direct pond-volume temperature.

## Prediction

The records support retrospective scoring. Historical publication delays and calibration errors are unknown.

## Decision

Keep all eight eligible forecasts and stress-test the clocks and reporting age.

## Limitations

Both instruments are on the slough side near the bed. They neither measure pond-interior temperatures nor directly identify exchange through another gate. Two nearby instruments share weather and tidal events.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep all eight eligible forecasts and stress-test the clocks and reporting age.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-records-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-records-20261229.json)
