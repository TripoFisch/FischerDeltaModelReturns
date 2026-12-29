# Does the mismatch persist in the slower state at individual sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-biastransfer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A signed discrepancy that survives every quarter of a tide improves average error at the cost of local losses.

## Question

A low-frequency gauge offset accumulates from unresolved tributaries, datum, scale, depth or model error. Its sign can outlast the tidal component.

## Method

Take the prior 25-hour difference between the meter and warmup model at the meter. Apply it only to the named forecast, either as a constant difference, local scale, smaller common signed discrepancy or slow decay over one and seven days. Separately shift the forecast mean to the recent mean as a deliberately strong local anchor. Require stable measurements through issue. Limit comparisons to the prior-supported modeled gauges for the warmup method. Do not alter salt flux or use held readings to change other stations.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

Only 182 starts had the necessary earlier point forecast. All other estimates stayed untouched. On the full 233, a constant shift gave 419.88 µS/cm, a multiplicative shift 422.16 and the shared signed shift 402.10, compared with 433.93 before.

A seven-day decay gave 402.75 and 218 breaches of the station threshold. A one-day decay reached 426.19 with 23 breaches. The shared shift failed 281 times and increased full-period error by up to 400.65 at Roaring River.

The shared shift reached 420.28 on day 14 but its median relative full-period change was zero. No archived DSM2 location received this correction.

## Physics

An earlier offset is sometimes persistent. It can also be a mobile salinity front or a point measurement effect.

## Prediction

A favorable mean cannot justify changes at stations that are worse after a freshening episode.

## Decision

Reject a universal offset. Keep the earlier sign test for process diagnosis.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-biastransfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-biastransfer-20261229.json)
