# Can two thermal time scales handle an autumn cooling or spring warming event?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-heat-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

A fast and slow weather response reduced November error, with spring left untested in the original comparison.

## Question

Can the forecast air anomaly warm the slow background and the near-bed contrast at different rates without double-counting the last day?

## Method

Center the model air trajectory on the first forecast day as in the earlier failed response. Hold the prior day’s water residual fixed, add 0.25 times a filtered air-change anomaly to the harmonic solution, and compare against the prior day-one air response and the independently chosen fortnight24 control. The anomaly uses trailing daily air means. It starts from the initial air mean and responds at each 15-minute midpoint. The primary weather response is a 50/50 combination of a 24-hour and a 120-hour first-order reservoir.

Two independent alternatives challenge that design. First keep just the 24-hour response while retaining the held water offset. Second replace the persistent water residual with the previously specified robust three-day drift, and drive the 24-hour atmospheric response with the deviation from its own straight line through the first and last modeled day means. At both ends of that line use a constant continuation. Separate long-period changes already represented by the water trend from shorter weather disturbances.

Repeat on nearest-grid forcing and the common six-hour cadence. The entire air trajectory is a retrospective forecast product. Do not use a future water reading or a verified future air observation. Compare all air methods on the same observed water times and retain late-lead and thermal exposure diagnostics from the earlier plan.

## Measured

Require the primary pair of reservoirs to reduce pooled RMSE relative to both earlier frozen estimators in each season without degrading any issue or days 8–14 by over 0.1°C. A change that reverses at common 6-hour cadence or the nearest grid cell remains exploratory.

## Results

The two-reservoir response missed by 2.608°C against 3.063 for the local fit and 3.062 for the earlier fortnight-based air response. It improved all four November site and issue comparisons against the latter method.

The fast-only response scored 2.523°C. Continuing the recent water trend while removing the straight-line component of air temperature scored 3.354°C.

No March issue had full forcing in the primary study. The independent Wednesday retrieval later measured a spring loss.

## Physics

A thermal reservoir with two fixed time scales cannot distinguish local atmospheric forcing from incoming water of a different temperature.

## Prediction

The November comparison is supported. The primary two-season decision requires both seasons with matching weather.

## Decision

Keep the primary weather finding incomplete and preserve the full station-only control on both dates.

## Limitations

The two air time scales represent sensitivity to atmospheric heat flux. No field surface heat budget, actual thermocline or absolute air-to-water conversion was measured.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the primary weather finding incomplete and preserve the full station-only control on both dates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-heat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-heat-20261229.json)
