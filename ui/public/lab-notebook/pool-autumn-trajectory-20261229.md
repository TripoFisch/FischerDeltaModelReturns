# Can prior water trajectories reduce autumn day 14 error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-trajectory-20261229.html) · Cool-season water quality · 2026-12-29 · completed

A 14-day analog improved the earlier autumn sample and doubled temperature error in the later one.

## Question

Do earlier complete histories help predict temperature and dissolved oxygen beyond the duration of a local pulse?

## Method

Apply the identical earlier 14-day nearest-neighbor, trailing seven-day drift and damped drift candidates to the new periods. A nearest sequence must have ended by launch. Use the daily mean fallback with separate counts. Apply the original post-cutoff removal check.

## Measured

Require better daily and day 14 RMSE and MAE than the primary rule and all controls on common support, including both clock checks in both periods. Inspect invalid values, early fallback and adverse effects on alerts.

## Results

Only 14 and 18 starts had at least five completed analogous trajectories. On them the day 14 temperature error changed from 1.236 to 1.155°C in 2024 and 0.618 to 1.308°C in 2026 against a prior daily mean.

A free seven-day trend extrapolation scored 2.476 and 1.994°C on its eligible starts. Decaying that trend gave 1.428 and 1.027, still above the prior daily mean at 1.398 and 0.890.

## Physics

Recent trajectories can miss an operational or atmospheric change despite a similar initial state.

## Prediction

The analog and both trend rules failed the common-support transfer test.

## Decision

Reject these alternatives for day 14. Look for archived operating or meteorological information beyond the initial state.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-trajectory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-trajectory-20261229.json)
