# Can the archived summer air reproduce the published slough forecasts exactly?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marineheat-weather-20261229.html) · Water temperature on a marine edge · 2026-12-29 · completed

The same retrospective summer weather reproduced the two published slough input series exactly.

## Question

Can one historical control forecast provide consistent point forcing both near the Gate and inland?

## Method

Use only the eight previously received NOAA GEFS retrospective control files for 15 and 29 July in 2016 and 2017. Reconfirm checksums and generation class. Re-extract 2 m fields at the two existing slough and two pier positions. Require exact agreement with the published Alviso air series, valid issue seconds, 96 monotonic lead times per station, bilinear and nearest spatial values, and the original 336 h cutoff.

Check prior temperature clocks through the published USGS July retrieval envelopes. Keep accepted, unique, approved, unqualified samples within 90 s of quarter hours. Reuse nominal quarter times for the Alviso summer control, with a separate true-time sensitivity. Other tests use the exact same sensor clock choices as in the prior study. Verify an exact replay of every earlier slough fit and key weather terms before considering new results.

## Measured

Any failed weather clock, missing issue, unsupported station or failed reconstruction remains explicit. Exact same-source weather and reproduction of the prior local and air controls are required before seasonal scoring.

## Results

Eight GEFSv12 archive parts supplied 96 forecast leads per launch through hour 336 at four locations. Every extracted 2 m series at the earlier two gauges matched the archived pairs.

The six scored slough cases reproduced the five historical water controls and the fortnight air response to within 10⁻⁹°C. On the actual instrument clock, the fortnight error changed from 0.730821 to 0.730804°C.

## Physics

The common weather source preserves forecast lead and avoids substituting observed future air.

## Prediction

No real-time availability is established. The input fields were generated after the nominal launches.

## Decision

Retain the matched source for historical comparison only.

## Limitations

GEFSv12 retrospective products were generated after the historical launches and use a different spatial resolution after day 10. Holding these dates fixed controls sampling without establishing the reliability of a historical issue.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the matched source for historical comparison only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marineheat-weather-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marineheat-weather-20261229.json)
