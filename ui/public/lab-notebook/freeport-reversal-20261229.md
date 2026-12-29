# Can an amplitude correction preserve net delivery and the time of each reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-reversal-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A partial amplitude change protected total flow and most local comparisons.

## Question

A uniform multiplier changes net freshwater delivery. Could the tide change amplitude while holding both flow direction and integrated volume fixed?

## Method

Accumulate modeled positive and negative crossings separately. Scale the smaller volume by the same positive ratio as the previous experiment and add that absolute volume change to both parts of the signed flux. Test the full change, half the change and a separate change per tidal day using the whole forecast to resolve amplitude. Identity for one-direction flow and final segments shorter than 12 hours. Verify timing and integrated volume against machine tolerance.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The equal-volume correction reduced 265.82 to 217.24 m³/s and won 21 of 24. Two whole cases regressed more than 5%. Rebalancing within tidal days gave 219.74. The half response gave 235.66, winning 23 and crossing no 5% whole or weekly limit.

The half response reduced final-day RMSE from 258.46 to 230.82. Integrated changes over native 300-second samples were below 0.0001 m³. The five-minute flow signs were unchanged. Tiny changes after interpolation at a reversal are possible.

## Physics

Changing the entering and leaving volumes by equal absolute amounts preserves net delivery. Doing this at a meter alone cannot prove that neighboring currents can carry the change.

## Prediction

The half response warrants network tests. The stronger variants fail the individual station rule.

## Decision

Keep the smaller response as a research comparator. Require closed water and tracer tests before any transport change.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-reversal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-reversal-20261229.json)
