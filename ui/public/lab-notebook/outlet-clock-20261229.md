# How does the Bay extension’s own daily outflow input compare with the revised water account?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-clock-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The two daily water accounts disagreed by 93.60 m³/s on average, or 14.33% of mean absolute revised outflow. Every daily label was available. None supplied a first-publication time.

## Question

The Freeport-only proxy failed. The Bay extension uses the CDEC daily DTO estimate. Does it report an aligned estimate of the daily net Delta outflow, and what timing could be defensible in a forecast?

## Method

Collect sensor 23 at station DTO for the three approved periods. Use an exact HTTPS endpoint, 1.5 MB per response, no redirects or retries. Confirm numeric and string status fields, duration, station, units, duplicate clocks and missing values against the existing CDEC adapter. Archive source hashes. For the primary diagnostic require a finite flow in the documented adapter range and explicit calendar day. Report every CDEC flag. Include a separate no-flag sensitivity. Compare against retrospective DWR Dayflow from earlier research in cubic metres per second on the same local reporting day, and at fixed offsets −2 through +2 days. Use the same set of dates for those five comparisons and preserve complete contemporaneous support separately.

Check timestamp labels against the adapter’s fixed Pacific standard convention, distinguish date, observation and release fields, and compute the possible advance relative to the end of a local standard day and a civil Pacific day. Do not use timestamp alone to infer receipt. Count all years and gaps, summarize all matched and both low- and high-outflow quartiles, average bias, root mean square, mean absolute difference, sign error and absolute discrepancy relative to mean absolute Dayflow net outflow. A single discrepancy is not attributed to a faulty meter. Preserve the DWR mass balance and name the difference between upstream input and net flow.

## Measured

Consider the two series broadly consistent only with ≥90 percent matched days, under 10 percent mean absolute relative discrepancy and no sign mismatches in each annual panel and the low and high quartiles, plus no contrary evidence in the unflagged subset. Report isolated differences over 100 m³/s with both adjacent days. Do not infer a timestamp shift from an apparent empirical lead. Any influence on forecast inputs requires separate date and availability controls.

## Results

The CDEC adapter recovered 1,004 days without duplicate clocks, flags or gaps. All reported the same observation date and date field. Midnight is 24 hours before the end of that fixed standard day. Relative to civil midnight at the end of summer days it can be 23 hours early.

Ten signed differences crossed zero. The low-flow relative difference was 21.53% pooled and reached 40.05% in 2023. Eighteen of 226 differences larger than 100 m³/s had smaller differences on both adjacent days.

Across 996 dates available at every offset, using the following day's DTO would reduce mean absolute difference from 93.71 to 73.71 m³/s. That gives no evidence the value could have been obtained on the preceding day.

## Physics

Both estimates use water-account inputs. They do not independently measure exchange velocity or identify the cause of timing differences.

## Prediction

Historical labels alone cannot establish the value a forecaster had. The consistency test failed.

## Decision

Keep the daily clock unchanged and test deliberately stale readings. Require true arrival timestamps before relying on fresher daily inputs.

## Limitations

Both data series estimate a water balance. They do not constitute independent current-meter measurements, and historical data may contain later corrections. Sensor 23 can have different meanings at other stations.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the daily clock unchanged and test deliberately stale readings. Require true arrival timestamps before relying on fresher daily inputs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-clock-20261229.json)
