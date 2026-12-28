# When is a single salt reading a poor guide to the daily mean?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-uncertainty-20261227.html) · Delta salinity · 2026-12-27 · completed

Allowing for the tidal swing improved 22 of 25 records and kept 25 wins over DSM2 in the short replay. At Mossdale, error rose 8.5%, above the agreed 5% limit.

## Question

Can the modelled tidal range identify where holding a point observation distorts the background?

## Method

Repeat the slow salt study on identical complete blocks. Only change the background when the last reading is strictly outside the entire forecast range. Move by half the distance to the nearest end of that range. No gauge-specific switches.

## Measured

Per-site paired RMSE versus prior model, DSM2, last and first experiment. Changed blocks, bias and losses by issue family.

## Results

Allowing for the tidal swing improved 22 of 25 records and kept 25 wins over DSM2 in the short replay. At Mossdale, error rose 8.5%, above the agreed 5% limit.

Of 55,896 eligible hours, 33,582 in 1,505 blocks changed. The test shifted the forecast halfway across the gap only when the last value was outside the predicted range. There were no floor hits. Improvements covered 20 stations in the first group, 22 late, 22 after a gap and 17 in the evening.

First Mallard error fell from 1,267 to 1,137 µS/cm, still above 929 holding steady. At Mossdale the error rose from 67.17 to 72.91 µS/cm. FAL and Montezuma Slough also worsened slightly. Wins against the last reading went from six to eight.

## Physics

Accounting for the range prevents corrections based solely on a normal tidal excursion. It does not establish how storage, travel time or mixing should change.

## Prediction

Retrospective gains leave 17 of 25 sites without a win over holding steady. Only a subset of older blocks can support the hourly check.

## Decision

Reject a general correction. Test the actual salt storage and flow exchange in the marsh and the upstream freshwater inputs separately.

## Limitations

The same completeness and last-reading rules remove 22,552 hours, including all partial recent blocks. These results are separate from the historical fortnight score.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject a general correction. Test the actual salt storage and flow exchange in the marsh and the upstream freshwater inputs separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-uncertainty-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tidal-uncertainty-20261227.json)
