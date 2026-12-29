# Can the model switch tidal movement on only where an instrument sees it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-flow-listener-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Suppressing a tidal pattern when earlier cycles disagree is too blunt to improve both years.

## Question

Verona and Freeport had very different skill. A gauge with little tidal velocity may be best left alone. Can a causal prior-window check identify the difference without using any verification readings?

## Method

Use two independent 21-day fits immediately before launch. Require positive phase agreement (positive vector dot product) and gain over a 25-hour mean in predicting tide anomalies on the last 14 pre-issue days from the older fit. Apply the four-component fit only then. Alternate reliability weights are a bounded amplitude correlation and the minimum amplitude ratio across the two fits. Test across both years without selecting thresholds from scores.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

On 43 earlier comparisons, the all-or-nothing check changes 200.63 to 200.69 m³/s. A continuous agreement weight gives 200.03 and improves 31 comparisons. In 2026 the continuous rule changes 211.96 to 212.21 and improves only 31 of 72.

Weighting by the ratio of the two amplitudes creates three full-window losses above 5% in 2024 and six in 2026. The continuous phase agreement alternative stays inside the weekly limit but misses the average error test.

## Physics

Amplitude changes can be a real response to river and spring-neap conditions. A changing signal is not evidence of a failed gauge.

## Prediction

The selective rules need longer histories than the plain 21-day fit, so only common starts count.

## Decision

Reject a general amplitude switch. Keep the ordinary four-component solution as the control.

## Limitations

The indicator uses only earlier anomalies. The comparison does not classify an instrument as healthy or faulty.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-flow-listener-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-flow-listener-20261229.json)
