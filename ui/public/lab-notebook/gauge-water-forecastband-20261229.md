# Can forecast uncertainty be estimated using only the completed dates available at issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-forecastband-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An 80% conductivity interval missed its target in April 2018 by more than 36 percentage points.

## Question

A station forecast without historical error bars can hide the uncertainty of its current regime. A few records cannot establish calibrated probabilities.

## Method

Use only previously completed and scored April and September 2017 trajectories as analogs for 2018. Add the pre-existing 2022 trajectories for 2023. Never include a later completion. Take the earlier signed central 80% range for fourfold departures, pooled by day and normalized by local prior mean, prior standard deviation plus 3% floor, or unscaled. Compare with using only the same time of year. Show mean width and interval penalty beside coverage by day, date and site. Report the count of independent calibration dates. Test a preceding-day-only error rule as a baseline. No changed prediction or recalibration after seeing 2018 and 2023.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

Pooled by eligible site-day, the same-season local-mean method covered 75.7% overall and 72.1% on day 14. Width averaged 607 µS/cm and interval penalty 1,590. Giving each calendar day equal weight instead reduced coverage to 69.7%.

Coverage ran from 43.8% in April 2018 to 84.0% that September, 82.8% in April 2023 and 69.4% that September. In 2018 only two earlier launches existed and just one matched the season. Four were available for 2023.

Scaling by prior variation with a 3% floor across seasons covered 83.4% but required width 1,510. The unscaled interval covered 73.2% at width 341 and the recent daily difference covered 51.6% at width 456.

## Physics

Pooling station errors increases the number of measurements, not the number of independent weather and tide sequences.

## Prediction

An aggregate close to target concealed severe conditional undercoverage. A date arithmetic cleanup reproduced both interval files byte for byte.

## Decision

Withhold any claim of calibrated 80% limits. Preserve both aggregation methods and the small calibration counts.

## Limitations

A site start is one gauge on one date. Conductivity in µS/cm is measured at a point and is an indicator of salt. Each eligible site start carries equal weight. The 2018 and 2023 dates were held away from method selection. The later archive does not establish real-time availability or guarantee identical quality flags at issue.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2018 and 2023 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted. Experiments on 2017 and 2022 are the development reference. This confirmation uses separate feature and outcome periods. This is not a DSM2 replay.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-forecastband-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-forecastband-20261229.json)
