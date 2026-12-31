# Can the upstream river tell us when the salt at Mossdale or Freeport will change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-river-signal-20261231.html) · Forecast verification · 2026-12-31 · completed

Two upstream flow gauges anticipated part of the late change in conductivity at Mossdale. The same rule lost ground to DSM2 at Freeport and made the newer three-day starts slightly worse at Mossdale. None of the seven alternatives qualified.

## Question

Does an issued upstream discharge pulse explain more than the recent concentration or a forecast tidal pattern alone?

## Method

Use the exact salt records from delta-flow-event-20261231. For the independent upstream boundaries compare Mossdale on channel 6 with the San Joaquin flows at Crows Landing and Newman. Compare Freeport on 414 with the Sacramento flows at Verona and below Wilkins Slough. Use only the common river fields archived in the same publication as the two Delta versions. Require the same release, issue, publication token and publication time. Do not use DSM2 Delta fields to construct a candidate. Use the nearest two forecasted upstream stations rather than a near-boundary flow which was not archived on these starts. Preserve all other sites at their steady-envelope estimate.

For 25-hour means of the admitted station histories test three families of signals. First remove only slow changes to obtain the steady control and test holding the last reading with no tidal pattern as a second control. Next estimate a response between day-to-day changes in log flow and conductivity at lags of one through seven 25-hour blocks. Choose lag using only earlier absolute errors. Require at least twelve changes and improvements in both halves of the earlier history over zero change. Use the same method with a fixed three-block lag as a check. Limit cumulative response by the range of the historical conductivity means. Third, find analogues of the most recent three-block flow shape in the earlier month. Use only earlier matching shapes with a complete subsequent block. Take the median observed concentration change of the five closest shapes and apply that causal rule to the sequence of forecast and historical flows. Test whether the two gauges independently give the same sign, retaining the smaller signed change on agreement and zero otherwise. These are tests of statistical response, without moving any water between cells.

Use sequentially indexed 25-hour averages with the newest paired observation block ending at the last mutually supported time. Preserve the first 24 hours after publication. Introduce the alternatives over the next 25 hours. Retain the earlier steady-envelope forecast when the salt or flow history or issued series is insufficient. Hold each input only at its own last forecasted time within a final incomplete block. Document missing data. Freeze all proposals before verification. Score all lead windows on the same paired observations. Require day 14 and full-window error below both published models and the preceding steady-envelope estimate at Mossdale. For a flow method require a day 14 improvement over the steady and holding controls as well. Require no deterioration on the later three-day starts or by over ten percent at Freeport versus the preceding estimate, and no increase in full or day 14 median or pooled absolute network error. Report effect of omitting December 15–17. None of these development comparisons can certify a general improvement.

## Measured

Signed responses, estimated lag and earlier support, successful issue joins, local and network conductivity errors, errors with one storm block omitted.

## Results

The upstream and local histories supported 30 of 35 launches for Mossdale and 33 of 35 for Freeport. The original comparison reproduced all 56,418 paired readings. The three calculation tests passed.

On day 14 the agreement rule cut Mossdale RMS error from 123.67 to 107.92 µS/cm. Issued Sturgeon and DSM2 both scored 116.69. Omitting December 15–17 still gave 106.20 against 115.32 for both issued models.

For Mossdale the full-window error fell from 77.05 to 75.37. The later three-day error rose from 46.43 to 46.58. Holding after the first day gave 42.95. A single-station analogue rose to 214.14 on day 14.

At Freeport the day 14 error rose from 18.74 to 19.59 against 19.21 for DSM2. The agreement estimate and the envelope control each won at 22 of 23 conductivity stations on day 14, but they lost at different stations.

## Physics

Earlier flow changes may carry information about water supply at Mossdale. The two stations share a river and their agreement does not establish the travel time or chemistry of the arriving water.

## Prediction

Even a large day 14 gain in one river left an earlier issue window and the other river worse. The analogue method could repeat an unrepresentative earlier change many times.

## Decision

Retain the prior forecasts. Test whether a real change must exceed ordinary local movement before replacing the existing slow estimate, and separate that question from the delay in replacing local water.

## Limitations

Tributaries, withdrawals and unknown source chemistry separate the upstream gauges and the conductivity stations. A statistical lag is not a measured transit time.

Many historical windows overlap. The available flow and salt comparison set was previously explored.

## Reproduction

Follow README.md to rerun the pre-issue reconstruction, verify the two previous digests, and score all alternatives on the original paired archive.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Retain the prior forecasts. Test whether a real change must exceed ordinary local movement before replacing the existing slow estimate, and separate that question from the delay in replacing local water.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-river-signal-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-river-signal-20261231.json)
