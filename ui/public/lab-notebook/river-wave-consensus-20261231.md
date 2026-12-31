# Can earlier river forecasts distinguish a real wave from a changing estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-wave-consensus-20261231.html) · Forecast verification · 2026-12-31 · completed

Allowing for six hours of uncertainty in arrival lowered the typical error from 2.970 to 2.942 m³/s. Yet it beat agency guidance at only eight of fourteen gauges, down from twelve for the earlier trial.

## Question

Can the agreement of consecutive forecasts about a change in river flow improve our predictions, especially after the first day?

## Method

Use the identical fourteen river sites, start dates, original California Nevada River Forecast Center (CNRFC) files and strict pre-start measurements from river-offset. The control retains the observed flow offset until a large forecast change erases it. Compare all alternatives to the control, issued Sturgeon, the original CNRFC values and holding the last measurement. The final value stays fixed beyond the published agency window. Never score an extrapolated value as an agency forecast.

For each model start compare its CNRFC trajectory to the most recent strictly earlier CNRFC issue available by that start. Subtract each trajectory's own estimate at the model start. Across their overlap test three alternatives. First retain the smaller same-direction change, otherwise hold. Second reduce the newer change according to the squared disagreement relative to its squared magnitude. Third give a full response when the older trajectory lies between the newer prediction six hours early and six hours late, reducing only for disagreement outside that range. Apply weights to the control's departure from the start measurement. Use the unmodified control without two complete estimates. Estimate no parameters from the observations being scored.

Require lower median station root mean square and pooled mean absolute error than the control and published Sturgeon on completed shared windows, early and later starts. Require no more than a 5% rise in median error on either later tail, day one, fourteen days or after the agency stops. Keep at least as many station wins over the agency and report any individual loss above 10%. Count matching times once in a separate check using the latest eligible start. Require replication on untouched dates and a water balance test before changing the solver.

## Measured

River discharge in cubic metres per second.

Every eligible time from the original station comparison with provider forecasts scored only within their actual span.

## Results

All 364 starts had an earlier provider issue. We found 26,936 shared samples among 27,664 forecast times. Both ends of the travel interval were available at 25,298. All 1,036 prior station and control scores reproduced.

On 18,071 pairs from completed windows, median station errors were 3.114 m³/s for issued Sturgeon, 3.136 for CNRFC and 3.403 for holding. The change control scored 2.970. Taking the smaller change scored 3.015, weighting by agreement 2.968 and allowing travel uncertainty 2.942. These beat CNRFC at five, seven and eight stations respectively. Issued Sturgeon beat it at nine.

Taking only the latest eligible forecast at 6,728 distinct times gave 3.193 m³/s for the change control and 3.006 for the travel trial. Its advantage survived that check, but only seven stations then beat the agency. The travel trial increased average absolute error in both the early and later groups.

All three protected the median over 14 days. Taking only the smaller change increased shared-window errors at three individual sites by more than 10%. The apparent gain from smoothing changes was uneven across gauges.

## Physics

Two successive forecasts can disagree because of a real change in the upstream water supply. Dampening that change can lose water from a predicted pulse.

## Prediction

All three variants failed the required count of station wins. The smaller median error does not establish better accuracy throughout the watershed.

## Decision

Reject all three for operational use. Test whether changing wave timing while preserving the river volume avoids the losses from smoothing flow changes.

## Limitations

December dates overlap earlier development tests. A later release or storm can change a forecast for good reason. The comparison cannot justify suppressing an observed flood wave.

Station estimates are not changes to routed water. The exact release time of each provider file was inferred from preserved file timestamps.

## Reproduction

Follow README.md with the same pinned river-offset archive. Check the full station tables and checks.json for losses.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Reject all three for operational use. Test whether changing wave timing while preserving the river volume avoids the losses from smoothing flow changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-wave-consensus-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-wave-consensus-20261231.json)
