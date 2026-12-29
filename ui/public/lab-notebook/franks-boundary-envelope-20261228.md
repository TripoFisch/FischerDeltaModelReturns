# Can the water surrounding a flooded tract identify a missing salt inventory?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-boundary-envelope-20261228.html) · Delta salinity · 2026-12-28 · completed

Three pre-issue gauges supported a local salt correction at Franks Tract only in August.

## Question

Does information on both sides of Franks Tract support a local correction without the damage of a network-wide salt start?

## Method

The network seed corrected August Bacon and Holland but spread errors upstream and into September. Test the prior-tide pool after the candidate Dutch and Emmaton changes. For a lagoon without an internal salt source, compare the mixed pool against the range of tidal-day means at the western feeders Dutch Slough and False River and the eastern Holland Cut exit. Require 18 hours with both ends covered at all three non-withheld sites. Only move a pool outside this envelope to the nearest edge when ALL three independent channel-mean discrepancies point the same way. Symmetric rule for too high or too low. Keep pre-existing gauge checks intact and account separately for the added or removed pool inventory. For sensitivity omit the channel-discrepancy check. No future readings, mixing constants, change of flow or retuning.

## Measured

A lagging pool can legitimately lie outside the current envelope. Require August Bacon and Holland improvements as in the zero-start trial against the paired run, no loss at Dutch in August, and apply the broad gates versus both the paired run and common prior. Do not promote the sensitivity. If no support report that. Report root mean square error (RMSE), mean absolute error and bias at all 43 sites including eight withheld, exact matching every 15 minutes, minimum 24 readings per comparison, full, 0-48, 48-120, 120-240, 240-336, week two and day 14 hours. Preserve times, water, forcing and holdout, nonnegative tracer and relative budget below 1e-6. Block adoption on any full-run or week-two RMSE regression above 5% on a supported gauge, worsening median paired relative RMSE or loss of aggregate wins over holding on either all sites or the withheld group for whole and week two. Show adverse bands including the last day. No tuning to these results. Only local research promotion.

## Results

The model was too fresh at all three channels. Their measured tidal-day means were 348.83 at Dutch Slough, 316.04 at False River and 257.19 µS/cm at Holland Cut. The pool moved from 146.09 to the nearest edge, 257.19.

Bacon Island full-run error fell from 84.20 to 72.81 and Holland Cut from 106.41 to 94.42. Week-two errors fell from 65.14 to 60.13 and from 86.00 to 81.34. Dutch Slough improved from 133.75 to 130.34.

Against the pair alone, 22 station runs improved and nine worsened. Rio Vista Bridge in August rose 2.24%. No full or week-two station exceeded the 5% loss limit. Dropping the sign check would have changed September 3 as well.

## Physics

Only the pool inventory is changed. The correction is separately recorded. Flow, tide and boundary forcing are fixed.

## Prediction

Local improvement survived the broader checks with no change in the number of wins over holding. The adjustment fired once in six starts.

## Decision

Keep the corroborated pool estimate as an experimental start with the other two changes. Keep both global seeds out.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

A pool can lag all its boundaries. This experiment has no independent interior reading and one activation. It cannot prove the original cold start is fixed.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep the corroborated pool estimate as an experimental start with the other two changes. Keep both global seeds out.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-boundary-envelope-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-boundary-envelope-20261228.json)
