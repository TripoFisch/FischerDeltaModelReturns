# Should the measured current be projected in the direction of the gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-phase-point-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the actual simulated point changed flow error by much less than the phase fit.

## Question

The first three days fit both velocity and derivative but inference may depend on discharge versus transfer through a cell. Different sampling locations and clocks change the conclusion.

## Method

Repeat the frozen projection at the end sections, midpoint, originally projected location and actual channel smooth interpolation in the model. Establish when flow is averaged relative to reporting, preserve the original sign convention and all four targets. Compare whether discrepancies can be explained by a small location shift. Use offsets and public metadata only, no optimization against targets.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The original transfer estimate averaged 265.82 m³/s. Interpolating the simultaneous endpoint discharges gave 263.65, and sampling the internal section gave 263.45. End positions ranged from 248.60 to 269.67.

The three-day fit at the mapped native point gave 117.86 m³/s, improved all 24 tests and all 48 weeks, with direction correct 96.44% of the time. Endpoints gave 120.55 and 117.05 after calibration. The water replay itself reproduced all archived transfers.

## Physics

Time-centered water flux and an instantaneous local reading can differ. Two channels have only endpoint states. The other two have a single interior sample.

## Prediction

The large phase error survives the point check. Picking a site by its lowest error would be misleading.

## Decision

Use the mapped location and keep the point calculation as an independent diagnostic.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-phase-point-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-phase-point-20261229.json)
