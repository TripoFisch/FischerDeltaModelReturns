# How does the Bay extension’s own daily outflow input compare with the revised water account?

The Freeport-only proxy failed. The Bay extension uses the CDEC daily DTO estimate. Does it report an aligned estimate of the daily net Delta outflow, and what timing could be defensible in a forecast?

## Design

Collect sensor 23 at station DTO for the three approved periods. Use an exact HTTPS endpoint, 1.5 MB per response, no redirects or retries. Confirm numeric and string status fields, duration, station, units, duplicate clocks and missing values against the existing CDEC adapter. Archive source hashes. For the primary diagnostic require a finite flow in the documented adapter range and explicit calendar day. Report every CDEC flag. Include a separate no-flag sensitivity. Compare against retrospective DWR Dayflow from earlier research in cubic metres per second on the same local reporting day, and at fixed offsets −2 through +2 days. Use the same set of dates for those five comparisons and preserve complete contemporaneous support separately.

Check timestamp labels against the adapter’s fixed Pacific standard convention, distinguish date, observation and release fields, and compute the possible advance relative to the end of a local standard day and a civil Pacific day. Do not use timestamp alone to infer receipt. Count all years and gaps, summarize all matched and both low- and high-outflow quartiles, average bias, root mean square, mean absolute difference, sign error and absolute discrepancy relative to mean absolute Dayflow net outflow. A single discrepancy is not attributed to a faulty meter. Preserve the DWR mass balance and name the difference between upstream input and net flow.

## Evidence and decision

Consider the two series broadly consistent only with ≥90 percent matched days, under 10 percent mean absolute relative discrepancy and no sign mismatches in each annual panel and the low and high quartiles, plus no contrary evidence in the unflagged subset. Report isolated differences over 100 m³/s with both adjacent days. Do not infer a timestamp shift from an apparent empirical lead. Any influence on forecast inputs requires separate date and availability controls.

## Calendar and protection

Independent historical research with Sturgeon 2.1.3. Read only the calendar 2021, 2023 and January–September 2024 public freshwater accounts from bay_shoal_20261229. For CDEC allow exactly three bounded public HTTPS requests for daily station DTO, sensor 23, 1 January–31 December 2021, 1 January–31 December 2023 and 1 January–30 September 2024. Stop on denial, rate limit or unexpected source. Keep raw responses outside Git. Do not request, load or infer records from 2025, C97 or any other protected campaigns. Preserve native comparison scripts and all controls, and keep the previous forecast periods and issue-censoring rules unless specifically pre-registered as a diagnostic. No USGS requests. No production changes. Run all numerical work on the designated compute guest.

## Limits

Both data series estimate a water balance. They do not constitute independent current-meter measurements, and historical data may contain later corrections. Sensor 23 can have different meanings at other stations.
