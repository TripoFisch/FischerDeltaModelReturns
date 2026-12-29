# Can fast and slow arrivals predict water temperature in unseen periods?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-temperature-20261229.html) · Independent water quality test · 2026-12-29 · completed

The independent two-path temperature test had no measured starts.

## Question

Does the original two-path temperature hypothesis survive two entirely different summers?

## Method

Fix the seven-hour and half-capacity bulk arrival kernels and the linear transition over hours three to eight. Retain the published shape, support and temperature offset. Compare to the selected shear rule, both fixed paths, the three controls and independently withheld histories. Include errors at day 14, disjoint starts and a shifted launch.

## Measured

Freeze the two-path temperature and upstream oxygen pulse from the earlier study. At each site and period evaluate against holding, repeating the previous daily mean and repeating the cycle. Require lower RMSE and MAE than each at hours 1–6 and 7–12 for both years, including a withheld hour and the alternate clock. For an operational result also require lower daily and day-14 error, full support, enough positive and negative events and no extra missed or false calls. Missing data and failures must remain visible. Exploratory alternatives do not replace failed tests.

## Results

For 2021 and 2023 the unchanged 48-hour history requirement excluded all 128 planned starts. Holding, the daily mean and cycle, the incoming shear pulse and both arrival paths therefore had zero shared comparisons.

A complete synthetic constant-temperature trajectory was reproduced to within 10⁻¹⁴ degrees. This check gives no evidence about real water at the gate.

## Physics

The geometry hypothesis still requires a measured transfer.

## Prediction

The earlier 20–39% reductions were observed on development dates, with no new temperature score available here.

## Decision

Preserve the exact two-path rule for a separately registered challenge.

## Limitations

Thermalito Diversion Pool on the Feather River. At WQ4 compare 336 hourly reconstructions with later CDEC WQ4 readings using only WQ4 and upstream WQ5 history available by timestamp. Two unseen transfer periods, August 2 to October 22 in 2021 and 2023. Start daily at 08 UTC for 64 days from August 5. Require the earlier 48 hourly pairs at both sites. Methods were developed on later years, so this reverse-time test cannot establish contemporaneous issuance. No competitor without an issue-matched site and quantity. Never use 2025.

Both calendar windows were empty at the two requested CDEC stations. The pre-existing 2024 and 2026 records cannot substitute for an independent test. No matched external product was established.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to verify the original source archive, computation and empty-support checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-temperature-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-transfer-temperature-20261229.json)
