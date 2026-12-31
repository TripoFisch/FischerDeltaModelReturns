# Does a flood forecast call for a different salt rule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-event-20261231.html) · Forecast verification · 2026-12-31 · completed

A guard for unusual flows brought the retrospective day 14 conductivity result to 22 of 23 gauges closer than DSM2. The guard never selected the alternative during the later three-day test. We cannot tell whether it distinguishes floods reliably.

## Question

Can the whole discharge forecast identify when flattening the salt trend would be unsafe?

## Method

Keep the flow-regime file fixed. Its final discharge change distinguished the late and early launches perfectly in the available history. These dates and their errors have been examined repeatedly. This is a development test of the trigger and its coverage. Even a clean pass would not demonstrate an out-of-sample improvement. Use no observed future discharge.

Compare three ways to describe a pulse at the same station. First preserve the earlier lasting estimate for the entire run if at any time its forecast log-flow change from the initial mean reaches the historical central 80 percent span. Second require that all forecast means stay between the earlier minimum and maximum complete-block flows. Third retain the earlier estimate once the net flow at any lead has at least doubled or halved from the first block. Each rule preserves the earlier estimate on gaps at the common source. Apply all three flags to two possible low-change responses, the steady mean and the earlier 25-hour memory rule, along the full corridor with no site-specific thresholds. Preserve the original first day. Count the number of launches meeting both sides of each condition in each historical sample and report dependence on dates. Require agreement on the sign of flow before applying a reduction.

Freeze all proposals before scoring and retain unchanged records at all other locations. Require a lower full and day 14 error at each primary gauge than the earlier lasting estimate, published Sturgeon and DSM2 with no deterioration on later three-day starts. Require no full or day 14 increase in network median or pooled absolute error, lower combined days 8–14 error at both primary sites and no loss over ten percent relative to lasting at either of the two transfer gauges. Retain the December 15–17 omission. Compare holding on the available subset. Require both trigger states within both full and later launch populations for an interpretable comparison and do not claim transfer if this is missing.

## Measured

Conductivity RMSE and absolute error, fraction of starts on each side of the condition, stability against block exclusion.

## Results

Two synthetic checks and all 56,418 historical full-window comparisons reproduced. Of 24 earlier launches, 22 had qualifying flow evidence. The envelope test retained a steady background on 13 of those 22, but on zero of seven later three-day starts and zero of four still later one-day starts.

With the envelope rule and a steady background, day 14 RMSE fell from 14.76 to 13.33 µS/cm at Georgiana, 14.96 to 13.74 above the Cross Channel, 19.45 to 18.74 at Freeport and 17.92 to 16.47 at Hood. All four beat the matching older DSM2 records.

The same alternative was closer at 22 of 23 conductivity records on day 14 and all 23 over the full window. On the supported subset it beat holding at 18 of 23 on day 14. Mossdale still trailed DSM2. The all-station day 14 median remained 57.57 µS/cm.

All six combinations passed the numerical criteria. None passed the required variation check. The later launches simply retained the prior estimate.

## Physics

An abrupt freshwater pulse can bring water of a different composition. The concentration changes during that transition are poorly constrained by the average before the pulse. The same hydrograph indicator can also distinguish seasons or software releases.

## Prediction

The guard separated some historical conditions. The apparent protection during later starts was an unchanged forecast, with no opportunity to check the alternative in those conditions.

## Decision

Do not promote a rule that may identify only the historical dates. Test the steady and changing estimates together on future observations, including the cases where the guard would prevent a change.

## Limitations

The forecast hydrograph itself can be wrong. Tidal aliasing after hour 48 and repeated use of the same launches limit inference. The previous experiment revealed date separation.

## Reproduction

Use the sealed flow-regime forecasts and the same pre-issue discharge histories. Follow README.md to inspect the full network and the actual choice counts.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Do not promote a rule that may identify only the historical dates. Test the steady and changing estimates together on future observations, including the cases where the guard would prevent a change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-event-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flow-event-20261231.json)
