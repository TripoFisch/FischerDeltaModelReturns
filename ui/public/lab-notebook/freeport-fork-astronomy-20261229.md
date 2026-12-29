# Can nearby frequencies be separated by using a longer astronomical record?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-fork-astronomy-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

More tidal constituents improved most flow predictions, especially at Threemile Slough and Middle River.

## Question

Twenty-one days of history cannot cleanly separate close tidal frequencies. Is the remaining day-14 loss timing, especially across spring and neap tides?

## Method

Use 60 days before each of the six original launches. Estimate a fixed astronomical basis containing M2 S2 N2 K1 O1 Q1 and M4, MS4 and M6 shallow-water terms with no trend after subtracting the fully observed 25-hour mean. Compare a separate 28-day fit and 60-day fit, both against the 21-day four-frequency case. A third alternative uses two independent 30-day fits and keeps the component-wise mean coefficients. Fit on real UTC clock. Reject censoring based on performance.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

A 28-day fit averaged 173.66 m³/s over 72 station starts compared with 211.96 for the earlier four components. It improved 65 and did not lose by more than 5% on a whole run against that control. The 60-day fit and a mean of two shorter fits gave 188.81 and 188.82. Day-14 RMSE changed from 231.92 to 182.35 with the 28-day fit.

Against the solver, the 28-day result won 17 of 24 at 224.48 against 265.82 m³/s. Direction agreement fell from 94.11% to 92.80%. It won all six at Middle River and Threemile, five at Rio Vista and none at Bacon Island. Bacon rose from 59.50 to 82.30. Day 14 won 15 of 24, averaging 228.94 against 258.46.

## Physics

A longer history can resolve more of the tide. It also mixes periods with different background flows.

## Prediction

This is encouraging at some gauges but the repeated Bacon Island regression prevents a general switch.

## Decision

Preserve the frozen 28-day comparator for the outside-year transfer. Withhold use as a hydraulic substitute.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-fork-astronomy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-fork-astronomy-20261229.json)
