# Independent autumn transfer at Thermalito

## Frozen work

Reuse [the earlier protocol](../bay_pool_transfer_20261229/design.md), [forecast and score implementation](../bay_pool_transfer_20261229/pt_eval.py) and [past-only alternatives](../bay_pool_transfer_20261229/pt_history.py). The summer 2021 and 2023 requests returned no observations. Check the alternative CSV format for the first of three earlier windows per year, without substituting different data for the original comparison. Then request October 23 through December 23 in 2024 and 2026, strictly after the last prior data files ended on October 22. Only these eight public requests are part of registration.

Freeze 44 daily launches from October 26 through December 8 at 08 UTC. Each requires 48 pairs of water temperature and oxygen at both WQ4 and WQ5 and predicts 336 later hours. Use the original fixed UTC minus eight conversion as primary and repeat without the last hour. For civil time interpret each measurement date in America/Los_Angeles, omit the ambiguous repeated hour, and withhold the final hour. Also test complete unflagged days and a launch 12 hours later. Empty or conflicting readings remain unavailable. Preserve raw and paired oxygen support. The fixed clock, issue time and alternate assumptions were chosen for comparison. The observation archive does not establish historical arrival times.

## Unchanged choices and decisions

At WQ4 test the earlier two-path bulk travel forecast for temperature and the day-on-day arriving oxygen pulse. Compare equally to holding, previous daily mean and repeating the daily sequence. Report alone the three alternatives from the earlier protocol for analogs from fully observed history, linear change and damped change. Keep the day 14 band from earlier launch errors strictly out of the selection. Apply the same 80% coverage, width and interval score tests. Twenty disjoint two-week windows cannot fit in this sample. Do not relax the calibration requirement.

Require lower RMSE and MAE over both hours 1–6 and 7–12 against each control in each period with both clock safeguards. An operational result also requires improved daily and day 14 metrics, complete observation support and no additional misses or false alarms for the earlier duration screens. Keep disjoint starts as a sensitivity and biology scenarios distinct from regulatory thresholds. No new tuning on either period. The screen and longer-range alternatives retain their own failure criteria in the separate plan hashes.
