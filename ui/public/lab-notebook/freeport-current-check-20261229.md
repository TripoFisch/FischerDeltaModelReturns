# Are the changes supported across locations and meter uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-current-check-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Current estimates retained much of their advantage away from slack, but timing is material.

## Question

Large flows can dominate the average and errors near slack can be smaller than timing uncertainty.

## Method

Report all four stations separately against all 24 starts. Stress observation time by plus or minus 15 minutes, amplitude by 3 percent, and examine quality flags. Count false reversals outside near-zero times separately at one and five percent of the prelaunch absolute flow RMS. Preserve all primary scores including exact zeros. Compare mean flow and tide errors per tidal day. Retain the meter's stated limitations and avoid interpreting a clock shift as field evidence.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

The original model disagreed on direction on 4.98% of readings outside 5% of recent flow RMS. The seven-day response reduced this to 2.78% and the three-day response to 2.73%. At the 1% threshold the original and three-day values were 5.70% and 3.38%.

The seven-day mean changed from 114.78 to 169.2 and 144.8 m³/s under earlier and later verification clocks. The contemporaneous solver controls were 343.7 and 204.4. With later readings the correction won only 18 of 24 and lost the local margin in six. Shifting verification amplitude up or down 3% gave 121.5 and 113.7.

## Physics

A 15-minute change is long enough to move a sampled discharge appreciably on a steep tide. A simulated timing stress cannot determine the instrument's actual clock.

## Prediction

The signal persists away from slack. Several site conclusions change under the later target clock.

## Decision

Retain native timestamps. Require separate tests for training-time and joint clock offsets before accepting an operational result.

## Limitations

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-current-check-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-current-check-20261229.json)
