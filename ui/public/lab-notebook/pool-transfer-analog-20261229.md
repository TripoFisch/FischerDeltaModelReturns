# Can the water's recent behavior inform the second week?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-analog-20261229.html) · Independent water quality test · 2026-12-29 · completed

The proposed comparison with completed earlier trajectories passed chronology checks but had no eligible real starts.

## Question

Can a library of fully observed earlier trajectories at the same reservoir narrow the day 14 error without borrowing from later years?

## Method

Use only earlier launches in the current period whose complete 14-day targets were observed before this cutoff. Compare a whole-day shift in temperature and oxygen derived from five nearest matched histories, a calendar drift from the trailing seven-day means and a damped seven-day linear change. Apply a no-change fallback when support is insufficient. Hold calendar, histories and targets fixed. Do not train on future trajectories.

## Measured

Require lower daily and day 14 RMSE and MAE than the unchanged primary forecasts and all controls on common support under both clocks in both years. Record fallback counts, separate success after eligibility and biological exposure failures.

## Results

On the complete synthetic calendar, 46 of 64 launches had at least five fully measured earlier two-week trajectories. Removing all post-issue readings left the forecast unchanged.

The earlier CDEC windows had no qualifying trajectories and no common targets for either the fixed control or the two local trend alternatives.

## Physics

The algorithm can restrict itself to prior observations. This does not establish predictive recovery of real changes in reservoir releases.

## Prediction

There is no new measured evidence for analogs, linear drift or damped drift.

## Decision

Retain the synthetic checks and test these methods only in a new registered period.

## Limitations

Thermalito Diversion Pool on the Feather River. At WQ4 compare 336 hourly reconstructions with later CDEC WQ4 readings using only WQ4 and upstream WQ5 history available by timestamp. Two unseen transfer periods, August 2 to October 22 in 2021 and 2023. Start daily at 08 UTC for 64 days from August 5. Require the earlier 48 hourly pairs at both sites. Methods were developed on later years, so this reverse-time test cannot establish contemporaneous issuance. No competitor without an issue-matched site and quantity. Never use 2025.

Both calendar windows were empty at the two requested CDEC stations. The pre-existing 2024 and 2026 records cannot substitute for an independent test. No matched external product was established.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to verify the original source archive, computation and empty-support checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-analog-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-transfer-analog-20261229.json)
