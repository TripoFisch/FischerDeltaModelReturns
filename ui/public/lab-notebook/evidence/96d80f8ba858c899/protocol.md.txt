# Vertical resolution, western sill conveyance and paths around Staten Island

Start from dda089349ad98e9a3ac10aa9e05212252dac4127. Preserve the [previous checks](../sixteenth/protocol.md), reference clocks, profile sampling, sensor positions, observation masks and conservation limits. Keep all trials out of the forecast service. No date-specific tuning, target forcing, clock shifts, edited observations or deleted tides.

## Rotterdam

Use all 27 previous periods and 342 tides for development. Retain the prior 76 comparisons, original 237 tides, post-opening check, February cluster and following crest, January pair and 2 February 2024 residual checks. Keep the last two validation windows as development checks, requiring lower deep RMSE on each, better peak MAE and no worse timing on the pair. Preserve the combined requirements of lower pooled deep RMSE, better peak MAE and no deterioration of timing, absolute peak bias, upper, middle or vertical difference RMSE. Require smaller absolute vertical errors at both 5 February 2022 07:00 and 7 February 2022 08:30 UTC than the failed ebb trial. Do not mask the spikes or adjust the peak detector.

Choose once by pooled deep RMSE, then peak MAE among fully eligible runs. Freeze code and choice in Git before obtaining any fresh observations. Use the first two nonoverlapping ten-day periods in [this ordered plan](plan.json) that pass the previous forcing checks with mean spin marine chloride below 11,000 mg/L and 90% coverage for each target. Skip dates already used for training or previously screened. Require deep RMSE to fall on each independent window, lower independent peak MAE and no worse timing on the pair and all combined checks. No reselection.

## Benicia

Use the same 19 periods and overlapping five-day flood comparison. Retain all 60 wins against the original, lower pooled deep RMSE and no worse upper, gradient or mean absolute deep bias. Keep the earlier ebb, flood, five-day, final day, rebound amplitude, timing, final sample and 20% final six-hour improvement requirements. Also require no worse mean absolute error at daily maxima on 10–13 February 2024. Check the disabled limit. Freeze a passing choice by lowest pooled deep RMSE before opening the reserved July 2023 and November 2024 periods. Retain the 66-comparison and both independent deep requirements. No reselection.

## Keansburg

Keep the four parent and nine shoreline controls. Test hydraulic routing around Staten Island. Keep the inverse Sandy Hook forcing separate from verification at Keansburg, South Amboy and the independent gauges. Leave the USGS levels, recording limits and published peaks unchanged. No chart readings may replace measurements. Compare sustained level and peak timing using the existing masks. Require complete observations, the correct peak order, wet probes, Courant number below one, no lost or limited flows, relative volume error under 1e-9, better paired RMSE, peak error at most 10 cm and peak and shoulder errors at most 15 and 30 minutes across grids and storms. Retain additional gauges and check for tradeoffs on opposite sides of the island.
