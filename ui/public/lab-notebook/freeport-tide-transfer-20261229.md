# Does the same partial tide forecast work outside all four familiar periods?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-transfer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A quarter adjustment toward a longer tide fit cut 14-day flow error from 232.38 to 215.97 m³/s on previously unused dates.

## Question

A stable conservative forecast may survive two more years with different river flow.

## Method

Keep the frozen quarter specification and two reference periods. Access the 13 USGS gauges on March 1 and August 1 at 08 UTC, 2019 and 2021, 30 days in advance to 15 days later. No tuning on their outcomes. Use the fixed 24 h delay and exact issue time, no 2025. Preserve dates with insufficient prior support.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Independent calendar transfer improved 42 of 45 nominal station starts. Median change was −4.52 m³/s. Holding the last measurement scored 786.02 and keeping just the 25-hour average scored 546.75. The partial tide beat holding at 42 starts.

March and August 2019 improved from 317.7 to 298.8 and 194.5 to 181.1. In 2021 the same months improved from 191.9 to 178.1 and 217.9 to 198.6. Site 381427121305401 lacked all four histories, 11312968 both August histories and 11455420 sufficient August 2019 targets.

After a 24-hour reporting delay, errors fell from 241.23 to 225.05 at 41 of 45 starts. Neither week nor the entire interval had a loss above 5% in the timing, gain or flag checks. The final day alone did have one such nominal loss, despite improving 37 of 43 and reducing mean error from 187.33 to 174.67.

## Physics

Astronomical variation in the preceding month helps separate fast reversals from through-flow. This fits a gauge, without inferring channel friction.

## Prediction

The earlier rule transferred to all four calendar means. A final-day loss limits its use for local extremes.

## Decision

Keep this as the benchmark for the next nonlinear transfer. Leave river boundary flows unchanged.

## Limitations

These are means of site-start root mean square errors in m³/s, with one vote per eligible pair. Discharge is signed in gauge convention. Forecast clocks were reconstructed from a later USGS archive. No matched issued competitor or network replay is available on these four dates. Seven of 52 nominal starts lacked sufficient history or targets.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-transfer-20261229.json)
