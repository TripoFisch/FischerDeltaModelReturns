# Is the extra tide stable enough to predict the next fortnight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-predictability-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Recent prediction errors can pick an effective local correction on average but can miss a bad week.

## Question

An extra constituent may be identifiable in a month of low flow but change when the mean river discharge changes.

## Method

Use an older 28-day regression to predict the last two prelaunch weeks and compare that with a 21-day regression on identical hours. Choose the best single fit, a normalized inverse-error mixture, and a bounded correction based on the predictable fraction of the extra signal. Fold by week, and report both alternatives where the recent record has gaps. Never grade an earlier prediction using a later change in the scored period.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Using only earlier evidence for the share of the extra tide drops the average from 200.63 to 164.08 m³/s on 43 matched 2024 starts. It wins 40. In 2026 it drops 211.96 to 175.49 and wins 66 of 72.

The inverse-error mixture averages 167.53 and 181.06 in the same two sets. Its largest weekly loss on the original clock reaches 5.6%. An unblended choice reaches 15.7%.

## Physics

The amount of information in a recent fortnight can change before the next fortnight. A prior-period advantage does not cap the next local error.

## Prediction

No tested adaptive rule passed every weekly comparison. The earlier window was scored as one fortnight rather than two independent optimization folds.

## Decision

Do not switch the tide using the preceding fortnight alone.

## Limitations

The same station supplies earlier observations and the independent future interval. The method does not measure velocity elsewhere.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-predictability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-predictability-20261229.json)
