# Does a prelaunch rehearsal detect overfit before issuing a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-rehearsal-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the preceding week to decide whether to trust the extra tide lost useful signal.

## Question

Some estimated harmonics predict the preceding week poorly. A one-week check can downweight an unreliable term before actually using it.

## Method

Fit a 21-day model ending seven days earlier. Calculate bounded least squares support for the additional terms on held residuals over that last week. Compare with the same fraction fixed, full correction, zero and a binary decision. Keep 24 h delays separate, freeze every vector before inspecting verification, and report day 14 separately.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Continuous and binary rehearsal weights scored 204.68 and 203.82 m³/s, with 35 and 34 improvements out of 45. An always-on quarter correction scored 201.34 with 42 improvements.

One quarter of the quarter signal gave 212.04. At full scale the fitted and binary versions scored 187.05 and 186.60, with four and five final-day losses over 5%.

The strong options reached 20.12% deterioration under the measurement checks, despite their lower average.

## Physics

A week does not span the modulation cycle and may represent a different river condition.

## Prediction

Rehearsal did not reliably distinguish reversals that would remain useful from ones that would fade.

## Decision

Reject the additional decision layer. Keep the constant partial correction as the reference to try elsewhere.

## Limitations

The reference already uses one quarter of the longer tide adjustment. Each extra correction is a second distinct addition to that same estimate. These four dates are now development records. Gauge estimates do not move modeled water. No paired DSM2 or external issued series is available here.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-rehearsal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-rehearsal-20261229.json)
