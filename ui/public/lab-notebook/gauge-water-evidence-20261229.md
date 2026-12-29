# Are the stronger meter predictions stable under temporal, geographic and measurement exclusions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-evidence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The fourfold reliability rule was resistant to stress over the full interval, but an individual high reading still matters.

## Question

Four historical launches are few independent tide and flow conditions. The measurement denominator and whether later records arrived can affect conclusions.

## Method

Freeze the weights unchanged for unflagged-only, 24-hour delay, ±3% changes and a last-value pulse. Compute per-issue, per-station and station deletion summaries and compare exposure. Include errors in actual units and limit inference from common weather windows.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

There were no excessive full-period losses over holding in any of the nine stress and comparison sets. Omitting any date still reduced the mean error by at least 44.1 µS/cm and omitting any station by at least 58.5 on the original readings.

A one-day embargo gave 124 of 143 wins and 383.8 µS/cm. The last-value pulse gave 138 of 142 at 545.1. That is a substantially higher absolute error than the unstressed 378.6.

Holding missed 13,213.25 hours above the preceding upper quartile and gave 5,286.25 false hours. The fourfold rule reduced these to 12,647.75 and 4,220.75. The ordinary ratio gave 11,977.75 and 3,665.25.

## Physics

Clock and gain changes are shared stress cases, not additional independent measurements.

## Prediction

The daily trade matters for interpreting exposure. An error relative to a damaged reference cannot establish actual skill.

## Decision

Retain the exposure tallies and both controls. Continue to report where comparisons are missing.

## Limitations

Review the four earlier gauge histories and the six 2026 hydraulic starts separately. Earlier histories were already examined. No issued forecast or independent operational score is established.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted. The four dates above have already been examined in the earlier gauge tests. In 2026 reuse six examined launches only as a separate development test. Coverage and missing records are retained. Do not pool these scores.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-evidence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-evidence-20261229.json)
