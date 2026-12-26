# Protocol for the eighteenth review

Start from 34733bddea77cca0486ba3724f4b309af9d141ca. Preserve the [previous controls and checks](../seventeenth/protocol.md). Historical replay selection is separate from the forecast service. Leave all observation times, depths, masking, events, external boundary records, peak windows and sample counts intact. Do not drive the model with scored observations or select a correction by date. Compare full trials only. Publish unsuccessful tests too.

## Rotterdam

Use the promoted fill-200 as reference across the 29 development windows and 370 tides. Test reconstruction of concentration across the moving interface or physical exchange at that interface. Apply the same rule to all three fixed depths. Verify water and salt conservation and bounded concentrations. Compare identical inputs with the new step disabled. Preserve all earlier successes against the controls they were earned against, including 76 original wins, the 237-tide subset, January timing, barrier reopening, February peaks, both former winter pairs and the two excursions. Require better deep RMSE and peak MAE than fill-200 with no deterioration of timing, absolute peak bias, upper, middle or vertical-difference RMSE. Require smaller deep and vertical-difference RMSE over 04:00–10:00 UTC on 5 February 2022 and smaller error in the deep change from 07:00 to 07:10. On the latest 28-tide pair require no regression of deep RMSE, peak MAE or timing. Keep these constraints on the combined run.

Rank eligible trials by pooled deep RMSE then peak MAE. Freeze the winner and code before acquiring fresh data. Use the first two windows from [this ordered plan](plan.json) meeting the previous forcing and 90% target coverage criteria with marine spin mean below 11,000 mg/L. Skip overlaps with old and previously screened windows. Require deep RMSE improvement on each, lower combined independent peak MAE and no worse timing. No reselection.

## Benicia

Compare with the retained current model. Keep the 19 periods, all 60 original wins, earlier daily peaks, main rebound, all ebb and flood, pooled, last five days, final day bias, end point and final six-hour checks. Also require no deterioration of deep RMSE over the final day and from the measured peak to the end of that day. Check zero intervention. Freeze the eligible trial with lowest pooled deep RMSE before using the two reserved periods. Keep both independent deep wins and all 66 comparisons. No reselection.

## Keansburg

Reproduce the four directional parents and nine shoreline controls. Test local propagation, storage or wave effects. Keep the original offshore reconstruction, fixed probe locations, measurements, published crest and masks. Evaluate crests separately from paired records. No substitution for missing digital samples. Require lower paired error, a peak within 10 cm and 15 minutes, shoulders within 30 minutes, correct peak order, complete observations, wet probes, Courant number below one, no lost or limited flows and relative volume error under 1e-9 across events and grids. Distinguish earlier unpromoted island routing from the reference.
