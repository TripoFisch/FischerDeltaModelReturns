# Can a successful HTTP response represent a missing thermometer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/piertrial-support-20261229.html) · Independent Bay pier temperature tests · 2026-12-29 · completed

Only two of four June station windows contained temperature records.

## Question

How much of the predeclared four-pier transfer can be scored without replacing a gauge?

## Method

All four HTTP responses succeeded. The first inventory stopped at the missing metadata field in Alameda 2023. The two 115-byte responses indicate no measurements for Alameda 2023 and San Francisco 2024. The remaining San Francisco 2023 and Alameda 2024 reports have 6,720 six-minute time slots per 28-day view with zero and three blanks respectively. No temperatures were inspected before registration.

Preserve the failed reader and response files. Reproduce that rejection and represent only the explicit no-data responses by wholly missing arrays. Require the original station, time, metadata and flag audit for the other two. No replacement requests, new dates, station substitutions, target interpolation or score rules. Publish source status separately from transport success.

## Measured

Keep the required four-case support check in force. The partial comparison may assess a mechanism but cannot pass the full transfer. In particular the observed site effect and year effect are now confounded.

## Results

NOAA provided all 6,720 six-minute slots for San Francisco 2023 and 6,717 valid readings plus three blanks for Alameda 2024. Alameda 2023 and San Francisco 2024 each returned an explicit 115-byte no-data message.

The original metadata check stopped. The additional reader reproduces both rejections, keeps every absent value missing and reuses all original acceptance rules. No additional request or replacement gauge was used.

## Physics

The public replies cannot establish the cause of missing measurements.

## Prediction

Site and year are confounded. Every candidate fails the required four-case support.

## Decision

Preserve both missing cases. Obtain a period with measurements from both gauges for the next independent comparison.

## Limitations

An explicit no-data reply is evidence that this request could not supply a score. It does not explain whether an instrument, an archive or the publication process caused it.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run compare_june.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve both missing cases. Obtain a period with measurements from both gauges for the next independent comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/piertrial-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/piertrial-support-20261229.json)
