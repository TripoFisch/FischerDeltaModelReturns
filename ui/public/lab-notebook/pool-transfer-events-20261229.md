# How reliable are temperature and oxygen exposure estimates outside development?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-events-20261229.html) · Independent water quality test · 2026-12-29 · completed

Neither historical window could establish a warm or low-oxygen exposure event at the gate.

## Question

Can the two frozen forecasts predict sustained warm or low-oxygen hours without extra misses or false alarms?

## Method

Estimate warm, low oxygen and combined scenarios with full-day support using the original screens. Distinguish six qualifying hours from uninterrupted runs, and repeated forecast days from distinct dates. Use shifted inputs and uncertainty near each screen. Report controls, coverage and physically invalid forecasts.

## Measured

Require both classes for each screen and no extra misses, false alerts or duration regression against any control in either independent period. Do not translate these scenarios into biological safety claims.

## Results

No complete WQ4 temperature and oxygen days were available in these samples. Both the six-hour duration and uninterrupted-run tests were unsupported.

Counts of missed events and false alarms would be misleading without measured days. Their output remained empty.

## Physics

An absent sensor record cannot establish that a biological exposure did or did not occur.

## Prediction

There is no basis for assigning the alerts a success rate.

## Decision

Keep exposure evidence unscored until the complete measured comparison can be run.

## Limitations

Thermalito Diversion Pool on the Feather River. At WQ4 compare 336 hourly reconstructions with later CDEC WQ4 readings using only WQ4 and upstream WQ5 history available by timestamp. Two unseen transfer periods, August 2 to October 22 in 2021 and 2023. Start daily at 08 UTC for 64 days from August 5. Require the earlier 48 hourly pairs at both sites. Methods were developed on later years, so this reverse-time test cannot establish contemporaneous issuance. No competitor without an issue-matched site and quantity. Never use 2025.

Both calendar windows were empty at the two requested CDEC stations. The pre-existing 2024 and 2026 records cannot substitute for an independent test. No matched external product was established.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to verify the original source archive, computation and empty-support checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-events-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-transfer-events-20261229.json)
