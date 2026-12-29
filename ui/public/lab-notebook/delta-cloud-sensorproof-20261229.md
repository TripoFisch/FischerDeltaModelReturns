# Can a conservative operator help short-term readings without a large long-term penalty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-sensorproof-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Requiring a common signed offset avoided a large loss but gave little improvement.

## Question

Local extrapolation can erase a residual just before different water arrives.

## Method

Combine the protected recent value with only past replay performance and multiply by displacement or fixed time from issue. Apply first as an anchored innovation that vanishes at the next tidal reversal, then as an unconditional additive offset with a 6.21 h decay, independently of all later gauges. Test a shared-sign floor jointly. Keep a zero-offset and a false-unit test. Check the largest protected loss plus missed gauges due to data gaps.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

The sign-protected offset averaged 433.02 µS/cm, improved 97 comparisons and beat holding at 98. The largest nominal increase was 0.43%, rising to 4.64% under a low reading.

An unconditional 6.21-hour additive offset improved the mean to 430.80 but failed three checks. Stopping a raw innovation at a reversal gave 430.15 and 65 failed checks.

## Physics

One deviant sample is enough to turn off the stricter common offset. A reversal need not fully replace water.

## Prediction

The sign rule was stable with fewer improvements than a volume-limited update.

## Decision

Retain both as experimental references for a joint comparison.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-sensorproof-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-sensorproof-20261229.json)
