# Are gauge and channel tidal amplitudes on the same scale?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-scale-match-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Changing the tidal range while keeping the modeled clock recovered part of the flow error.

## Question

The 28-day tide won on magnitude at 17 of 24 starts but lost on direction. Can modeled reversals be kept while restoring the measured amplitude?

## Method

Predict the original solver's oscillation after subtracting a running centered 25-hour mean. Use a single global amplitude ratio of the launch-time astronomical tide to that oscillation, once with native mean flow and once with a held 25-hour meter mean. Test a third method preserving the exact solver signs by scaling both flood and ebb with one positive factor. Add the unscaled control. Use no target measurements to estimate scale.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Over four gauges and six starts, the 28-day amplitude estimate on the modeled background gave 214.48 m³/s against 265.82, improving 20 of 24 but losing over 5% twice. With a held background it gave 215.95 and won 19. Both are historical point tests.

Scaling all signed currents reduced mean error to 212.07 and retained 94.11% direction agreement. That estimate changes integrated freshwater delivery, and three whole comparisons lost more than 5%.

## Physics

Measured tide range can inform the scale of the solver response but does not identify a correction to net water supply.

## Prediction

Improvements coexist with losses and altered delivery. The amplitude ratio is useful evidence for a constrained alternative.

## Decision

Reject unbounded rescaling. Test a correction preserving integral and reversal times.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-scale-match-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-scale-match-20261229.json)
