# Was the gridded weather actually available at both piers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/piertrial-availability-20261229.html) · Independent Bay pier temperature tests · 2026-12-29 · completed

The archived 2 m weather fields covered both piers at the necessary issue times.

## Question

Can we evaluate an air-driven temperature forecast without later weather or inland proxies?

## Method

Use only previously obtained GEFSv12 2 m temperature global control fields staged for 26 May and 9 June 2023 and 2024. Recheck approved source receipts, product and units, reference issue, validity epoch, modification times and exact coordinates. Accept operational fields only if both the index and data file report Last-Modified no later than 06 UTC of each calendar date. Each original issue is the preceding 12 UTC, 18 h earlier. Keep all raw evidence outside Git.

Re-extract bilinear and nearest spatial cells at San Francisco 9414290 and Alameda 9414750 using the earlier published locations. Verify all corners and reproduce the earlier Delta field-point check. Stop before any new water request if geometry fails, if a required date is unavailable or if any forecast period needs a new weather source.

These holdings contain three of four six-hour samples each day. Use hours 18 through 354 of each GEFS run for the 336-hour forecast, with a 12-hour maximum gap. Compare straight-line temporal interpolation with shape-preserving cubic and daily harmonic completion of the missing 12 UTC air temperatures. Retain all reconstructed versus actual counts. Compare nearest spatial cell and six-hour first sample held back to launch. No interpolation of water targets.

## Measured

Require 14 days of continuous cover per period with the first source time exactly at release and the last time exactly at the next fortnight boundary. All station coordinates must be bracketed by the forecast field. Any failed clock or level check remains unsupported.

## Results

Four sets of 44 GEFS control fields passed product, 2 m height, time, hashing and coordinate tests. The latest data or index modification preceded the relevant launch by at least 10.4 hours.

Each location is bracketed by the same 0.5° forecast-grid corners but uses different bilinear weights. Native coverage is three readings daily. The 14 omitted 12 UTC temperatures per issue were reconstructed from the same forecast, with no future observed weather.

## Physics

A global forecast supplied air at the correct area. It cannot resolve every local marine temperature gradient.

## Prediction

No water forecast is judged by the input audit alone.

## Decision

Use the issued air archive for this historical comparison and retain the interpolation sensitivities.

## Limitations

An archive timestamp is evidence about publication time. It does not prove the provider delivered any given local forecast, or that station reports or subsequent quality flags were then available.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run compare_june.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the issued air archive for this historical comparison and retain the interpolation sensitivities.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/piertrial-availability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/piertrial-availability-20261229.json)
