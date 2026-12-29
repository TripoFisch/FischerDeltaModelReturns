# Can the conservative instrument-only forecast replicate on dates not used to choose its weight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-confirm-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

On separate 2018 and 2023 starts the conservative estimate beat holding the last conductivity reading at 92 of 123 gauges and dates.

## Question

The fourfold residual-variance method had few damaging errors, yet it was developed on familiar records. An independent date test matters more than smaller differences on the same examples.

## Method

Transfer the exact fourfold rule and the already recorded ordinary, double, squared and disjoint-period alternatives to 1 April and 1 September in 2018 and 2023. Use the same 43 CDEC codes and 08 UTC clocks. Compare the two seasons and both years. Keep paired availability and stress failures.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

Fourteen-day RMS error fell from 400.67 to 340.75 µS/cm. Of 172 candidate starts, 49 lacked adequate data. Ten were usable in April 2018, 36 that September, 38 in April 2023 and 39 that September.

April improved from 79.02 to 78.82 in 2018 and 50.03 to 47.59 in 2023. September improved from 709.86 to 561.28 and 539.40 to 490.00. The unmodified weighting achieved 314.59 but had four full-period losses above 5%.

The conservative rule had no such nominal 14-day loss and three in week two. On day 14 it improved 72 of 125 from 420.22 to 375.17 with seven losses above 5%. Eligibility is window-specific.

## Physics

The method reduces the influence of uncertain fitted departures from the final reading. No salt mass is moved by this estimate.

## Prediction

The reduction transferred to the earlier dates. The gain in April 2018 was small, and some later windows failed protection.

## Decision

Keep as a forecast benchmark. Do not introduce it into the transport solver or advertise it as calibrated performance.

## Limitations

A site start is one gauge on one date. Conductivity in µS/cm is measured at a point and is an indicator of salt. Each eligible site start carries equal weight. The 2018 and 2023 dates were held away from method selection. The later archive does not establish real-time availability or guarantee identical quality flags at issue. A numeric serialization issue required conversion of NumPy scalar types for the saved evidence. Predictions were reproduced with unchanged formulas.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2018 and 2023 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted. Experiments on 2017 and 2022 are the development reference. This confirmation uses separate feature and outcome periods. This is not a DSM2 replay.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-confirm-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-confirm-20261229.json)
