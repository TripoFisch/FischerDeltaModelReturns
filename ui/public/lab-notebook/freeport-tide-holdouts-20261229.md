# Does the next tidal method survive earlier water years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-holdouts-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The conservative extra tidal signal improved 82 of 88 complete station forecasts in the two earlier periods.

## Question

A small gain in one fortnight is not enough to trust any new predictive rule.

## Method

Freeze all variants and order of preference before downloading the January 1–September 16 histories for 2023 and 2022. Use 13 USGS sites and March, May, July and September first-day starts at 08 UTC. Use only previous 60 d information, exact hours and a separate 24-hour delivery embargo. Include quality filters and independent station comparisons. No retuning within or after either year. Preserve unavailable sites, changed coordinates, provisional records and separate weekly failures.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Mean 14-day flow error dropped from 219.09 to 199.19 m³/s in 2022 and from 250.94 to 234.31 in 2023. There were 42 and 40 gains out of 44, and 43 and 38 wins against the last reading.

The one-day reporting delay still gave 41 and 39 improvements of 43. Neither weekly maximum loss under the input checks exceeded 3.40%. On day 14 alone one 2022 loss reached 5.7%.

The earlier development comparisons were 205.41 to 189.16 over 46 starts in 2024 and 211.96 to 196.54 over 72 in 2026. Only 24 also had a hydraulic reference, at 265.82 against 256.5 with the local fit closer at 15.

## Physics

A 21-day four-frequency representation cannot resolve every tidal mode. Adding a quarter of the difference from a nine-frequency 28-day representation is a conservative extrapolation.

## Prediction

This met the frozen weekly criteria across earlier periods. There is no matched operational rival in those years.

## Decision

Advance the local predictor to a new test without changing the hydraulic forecast.

## Limitations

Flow in cubic metres per second. Only the separate station prediction is tested. The forecast labels here do not imply that earlier readings were publicly available at launch.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-holdouts-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-holdouts-20261229.json)
