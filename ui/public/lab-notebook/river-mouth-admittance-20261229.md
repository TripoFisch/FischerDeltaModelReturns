# Do missing shallow-water interactions survive forecasting two spring-neap cycles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-admittance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Allowing shallow-water tides reduced 14-day flow error again. The real frequencies beat a deliberately shifted set.

## Question

A tidal wave entering a shallow bend can create harmonics and sidebands. A finite record can also turn slow drift into apparent modulation.

## Method

Use the same prior-only clocks as the independent 2019 and 2021 discharge test. Freeze the earlier quarter blend as reference. Add 2S2, M2+N2, 2M2+S2, K1+M2, O1+M2 and 4M2. Penalize newly added terms at 1% and 10% of sample size. As a negative control shift the extra frequencies by half a cycle per fortnight. Test only the added periodic signal on the fixed full and quarter scales.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The new reference is 215.97 m³/s over 45 station starts. A quarter addition at the six astronomical frequencies scored 205.51 and improved 44. A stronger penalty scored 206.89 with the same count.

Displacing the added frequencies half a cycle per fortnight gave 215.20 and one first-week loss over 5%. The full shifted response scored 213.65 and increased one full-period error by 10.57%.

The two partial physical corrections stayed within 2.31% of the reference at worst across both delays, all windows and measurement checks. Their full counterparts scored 194.80 and 194.16 but lost four and two last days by over 5%.

## Physics

Some disturbance recurs at known combinations of astronomical frequencies. A weak gain from the negative control limits attribution.

## Prediction

The partial correction improves the mean and keeps local costs small on these dates.

## Decision

Keep the six-mode partial fit for an independent calendar test.

## Limitations

The reference already uses one quarter of the longer tide adjustment. Each extra correction is a second distinct addition to that same estimate. These four dates are now development records. Gauge estimates do not move modeled water. No paired DSM2 or external issued series is available here.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-admittance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-admittance-20261229.json)
