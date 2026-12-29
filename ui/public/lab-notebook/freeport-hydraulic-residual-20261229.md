# Is the model wrong about the river trend, the tidal wave or the observation point?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-hydraulic-residual-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Replacing the modeled tide with four fixed frequencies weakened the regional result.

## Question

One can predict a gauge’s local oscillation while keeping the solver’s low-frequency water transport. Would that diagnose missing tidal flow without another water source?

## Method

On the four gauges with prior water histories, extract the initial 21-day observed tidal component and replace only the model oscillation for the 14-day target. Smooth the solver over 25 hours using only its forward predictions with explicit incomplete edges. Separate constant, linear and observed harmonic alternatives, and compare the standard channel output. Preserve the original verification grid and direction. Filter the observations after the run for a separate mean/tide error partition. Reject any interpretation as conservative feedback.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The four-site solver gave 265.82 m³/s. A 25-hour smoothed projection alone gave 808.09. Restoring the empirical tide on that background gave 280.50, winning 13 of 24 but losing by over 5% in ten starts.

Using a line or a constant for the solver background gave 280.20 and 280.45. On the final day, the filtered background plus gauge tide gave 306.62 versus 258.46 for the full hydrodynamic estimate.

## Physics

A fixed approximation misses the strength and timing of parts of the oscillation. The calculated tidal component of the hydraulic model carries useful information.

## Prediction

All three substitutes lost accuracy on the paired cases.

## Decision

Reject direct tide replacement. Test a correction to modeled amplitude and phase.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-hydraulic-residual-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-hydraulic-residual-20261229.json)
