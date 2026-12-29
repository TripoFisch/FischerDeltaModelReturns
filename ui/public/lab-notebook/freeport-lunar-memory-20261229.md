# Does a physically modulated tide need a new model of phase?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-lunar-memory-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Responding to the latest river flow changes little on average and leaves large individual misses.

## Question

A high river discharge at launch can change the speed, damping and direction of a reflected wave at a given station.

## Method

Use the preceding 56 days of observations to estimate a separate linear sensitivity of the complex astronomical coefficients to a trailing, slowly varying discharge normalized by its known range. Restrict level dependence to the strongest four constituents and damp collinearity with a fixed unit information prior. At issue freeze the local level or relax it to its 28-day median over one week. No post-issue mean velocity. Include a zero-sensitivity control. Check how much of each gain comes from mean level versus oscillation.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

On earlier data the frozen sensitivity, week-long relaxation and zero-sensitivity comparison give 174.03, 174.47 and 174.88 m³/s. In 2026 they give 184.79, 184.41 and 184.89.

The fixed response has weekly losses as large as 42.5% in 2024 and 12.4% in 2026 against the short clock. The same long fit without its response has still larger individual losses.

## Physics

A changing river discharge can modulate tidal currents. A single value frozen at launch is a poor description of changing releases.

## Prediction

The zero-response comparison still estimates the modulated basis jointly and evaluates at its median level. It is not a separate refit of all coefficients.

## Decision

Withhold this method. A physical model with scheduled and tributary forcing merits a separate test.

## Limitations

A first implementation accidentally required a centered anomaly at the last time step. The correction uses the trailing mean at issue independently of the centered training support. The main method hashes and earlier comparisons were checked again.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-lunar-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-lunar-memory-20261229.json)
