# Does resolving the tide help at gauges farther into the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-fork-transfer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Predicting the tide beat a recent mean at all 72 usable station starts, but did not always beat Sturgeon.

## Question

Freeport had a large reduction in point flow error. Can the same measurement approach work across rivers with very different tides?

## Method

Collect USGS Freeport, Verona and the eleven Delta net-flow sites in the current region configuration. For the existing six development dates use the last 21 days only. Predict the point observation from the last 25-hour mean plus the prior four-component tide, then with seven-day decay. Compare with the last 25-hour mean, last value, a repeated tidal day and the existing paired solver outputs at the four supported Delta gauges. Check the one-day and two-week results. Do not force a point correction back into the solver.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Twelve of the thirteen gauges had sufficient coverage for six starts. Old River near the Delta-Mendota Canal had 1,600 usable archive samples and no eligible launch. The observed last value averaged 931.90 m³/s RMSE. The last 25-hour mean averaged 592.26. Four tidal terms gave 211.96 and beat the last reading 69 times. Fading the tide raised error to 405.71.

Repeating a tidal day gave 592.73 m³/s on 63 usable starts against 234.79 with the fitted tide on those same starts. On the four-site solver subset, Sturgeon averaged 265.82 against 277.95 and won 12 of 24 against the local fit. Sturgeon beat the last reading on all 24.

## Physics

A constant forecast can start on a flood and be wrong throughout the ebb. Recent phases carry substantial information beyond a single discharge.

## Prediction

The success of a tidal description does not transfer uniformly to every site or improve on every solver output.

## Decision

Keep tidal fits and latest readings as separate benchmarks. Carry the four supported simulated sites into phase testing.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-fork-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-fork-transfer-20261229.json)
