# Is the conservative method useful in a difficult fortnight, including when a prior gauge value fails?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-tail-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The forecast missed fewer high-conductivity hours but produced more false alarms.

## Question

The last reading can be anomalous, stale or accurate to within the model improvement. The test must address both exposure and mean error.

## Method

On the same separate calendar, use the fixed original reading plus delayed, erased, isolated 30% pulse, two gain and two timing cases and unflagged verification. Score hours above the three previously defined thresholds, both false and missed hours. Use all cutoffs and deletions already recorded. Retain every result. No new model selection.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

Across 14,652.5 observed hours above the station’s prior upper quartile, missed hours fell from 8,081.5 to 7,815. False hours increased from 4,139 to 4,335.

A simulated isolated 30% spike gave 483.31 against 570.74 µS/cm when holding the disrupted value. The rule improved 115 of 123, with one 14-day loss above 5%. Omitting the final reading improved 96 with one such loss.

The gain and clock shifts yielded 91 to 92 wins. A full-day reporting delay changed the eligible sample. On that sample the error fell from 372.06 to 306.57, with 112 wins in 150 and three 14-day losses above 5%.

## Physics

A stale reading and an anomalous one are different failure modes. These are sensitivity tests, not findings that any specific sensor failed.

## Prediction

The original target protection fails on some disrupted inputs. The statistical threshold is not a biological limit.

## Decision

Retain alarm counts and stress cases. Do not use this threshold as a public warning.

## Limitations

A site start is one gauge on one date. Conductivity in µS/cm is measured at a point and is an indicator of salt. Each eligible site start carries equal weight. The 2018 and 2023 dates were held away from method selection. The later archive does not establish real-time availability or guarantee identical quality flags at issue.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2018 and 2023 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted. Experiments on 2017 and 2022 are the development reference. This confirmation uses separate feature and outcome periods. This is not a DSM2 replay.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-tail-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-tail-20261229.json)
