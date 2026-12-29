# How much of the longer tidal fit is safe to use?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-safe-tide-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A quarter of the extra tide signal improves average discharge error with a much smaller worst loss.

## Question

Across 2024 and 2026, more constituents improve most full forecasts but some weeks suffer. Could a fixed partial correction retain the gains on both windows?

## Method

Blend the 28-day and four-component patterns by one quarter, one half, and three quarters around the same trailing 25-hour center. The comparison with the weaker clock is diagnostic. Retain direct comparisons with the unblended longer fit, a last-reading hold, the 25-hour mean and available Sturgeon flow. Fall back to the smaller model only when support is missing. Quantify that count and keep exact weekly windows.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

For 2024 the four-frequency forecast averages 205.41 m³/s. The quarter and half corrections give 189.16 and 176.83. Each wins 42 of 46 comparisons. In 2026 they give 196.54 and 184.53 against 211.96. Each improves 69 of 72.

The maximum weekly deterioration of the quarter correction is 1.54% on the original clock across both years. It remains about 2.1% or less under the observation tests. The half correction reaches 4.7% on the original and 5.7% on the stressed comparisons.

Removing the most recent day still helps the quarter correction relative to an equally delayed basic fit. In 2024 the errors are 197.35 versus 213.45 and in 2026 they are 198.84 versus 214.36 m³/s.

## Physics

The small update preserves much of the established tide while admitting information about nearby frequencies. The fixed fraction is a statistical precaution.

## Prediction

The full detailed fit can do better on average. The chosen fraction sacrifices some of that gain to protect the worse weeks.

## Decision

Freeze the quarter update first and the half update second for additional earlier-year tests. Keep both out of operational transport.

## Limitations

The two development years have already influenced the choice of comparison. One of the 46 ordinary 2024 starts falls back to the basic fit. No rule here changes water volume.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-safe-tide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-safe-tide-20261229.json)
