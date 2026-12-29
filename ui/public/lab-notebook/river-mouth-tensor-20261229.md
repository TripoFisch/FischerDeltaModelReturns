# Do bends and shallow passages leave repeatable nonlinear distortions of the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-tensor-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The tide’s changing shape predicted later flow more accurately than adding new frequencies alone.

## Question

Flooding width and tidal friction can act on the whole incoming wave. A response to wave speed and level could generalize across harmonics with fewer parameters.

## Method

Fit signed and unsigned quadratic and cubic interactions of the oscillating prediction and its quarter-phase partner, plus diurnal by semidiurnal interactions. Compute all coefficients and orthogonalize against the original harmonics on the fitting sample alone. Remove the constant and test a tide-amplitude control, conjugate phase control and an inverted correction. Require zero residual on an exact harmonic input and finite forecasts for a constant record.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

A quarter of the fitted nonlinear signal reduced 215.97 to 201.34 m³/s across 45 pairs. The median paired change was −6.10. It improved 42 relative to the reference and beat holding in 42. All four date means improved, including 298.83 to 291.19 in March 2019.

The last day fell from 174.67 to 166.70 on 43 pairs, with 38 improvements. A 24-hour embargo gave 225.05 to 210.25 over the whole test. No tested case lost more than 4.69% against the quarter benchmark.

Swapping the phase variables scored 206.70, amplitude alone 207.58 and reversing the correction 233.20. Full strength scored 180.74, but produced five last-day losses over 5%. A pure harmonic left less than 5×10⁻¹⁴ of additional signal and a constant left zero.

## Physics

A recurring asymmetry in flow can be forecast from the wave and its quadrature. The gauge alone cannot distinguish bend physics from shallow storage or sensor response.

## Prediction

This is promising for a point forecast. It has yet to show robustness on unfamiliar starts or agreement on reversal events.

## Decision

Take the predeclared partial correction forward, with the full and reversed responses preserved as controls.

## Limitations

The reference already uses one quarter of the longer tide adjustment. Each extra correction is a second distinct addition to that same estimate. These four dates are now development records. Gauge estimates do not move modeled water. No paired DSM2 or external issued series is available here.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-tensor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-tensor-20261229.json)
