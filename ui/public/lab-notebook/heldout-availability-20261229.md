# What can we learn without replacing a missing sensor?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heldout-availability-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The three earlier records supported a western and central water-level check. They still do not establish the eastern response.

## Question

An unavailable eastern gauge blocked three distinct field periods. How much could we test on the other gauges while preserving those failures?

## Method

Post hoc subordinate diagnostic on the previously unsealed February 2022, September 2021 and April 2021 recordings only. Keep original model and measured exterior controls and the same two historically frozen candidates as in the new transfer. Use a single 300-second step. Preserve the complete spring branch result separately if any support is absent.

Repeat the original exterior and target requirements. Where a target lacks direct pairs, keep the scoring cells unavailable even if code 25 supplies a numeric signal. Require at least 90 percent direct matched clocks for a station to count. Apply that same station mask to every comparison. For the remaining two direct gauges report paired and code 00 RMS, bias, absolute error, rising and falling stage and daily n. No interpolation and no rerouting the missing gauge to a neighbor. Keep the original missing-site determination in every report.

## Measured

This is descriptive. No two-station result can pass the previous three-site rules. A supported pair supplies a test of the western and middle response, leaving the eastern branch unresolved. Never combine these with the unseen windows to inflate independent station coverage.

## Results

Every Marollegat timestamp was marked 25 in February 2022 or 99 in September and April 2021. None of the three periods passed the original direct three-gauge rule.

For Roompot inside and Stavenisse alone, April 2021 mean RMS shifted from 26.28 cm to 11.57 cm for the three channels or 11.91 cm for the moving flats. September 2021 went from 26.18 cm to 11.40 or 11.80 cm. February 2022 went from 24.98 cm to 11.87 or 12.13 cm.

## Physics

The two-site reductions concern only western and central levels. The missing station is the largest original error in both new trials. It cannot be represented by its neighbors.

## Prediction

Post hoc support analysis. These periods do not enter the independent transfer decision and do not test a forecast.

## Decision

Keep all three failures visible. Retain the two-site test as a separate sensitivity only.

## Limitations

Known exterior forcing throughout fourteen days tests transmission only. Current extremes, replacement gate laws, floods, dry regimes and operational timing require separate validation. Measurements and the 2019 bed can refer to different conditions.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep all three failures visible. Retain the two-site test as a separate sensitivity only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heldout-availability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heldout-availability-20261229.json)
