# How reliable are forecast ranges made from earlier local days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-bounds-20261229.html) · Independent water quality test · 2026-12-29 · completed

The empirical day 14 band had zero real verification support.

## Question

Can an interval learned only from completed forecast errors flag the true uncertainty before a new season ends?

## Method

Build equal-tail central 80% bands separately at each lead after at least eight measured past errors are known. Contrast with the earlier development interval, guard the issue-time cutoff and retain the lack of support at the beginning. Estimate day 14 coverage, widths and interval loss on common support.

## Measured

Do not recommend an uncertainty band lacking at least 20 disjoint starts or with empirical coverage below 75% in either new year. Also require lower interval score without wider bands than matched persistence. Report all missing periods.

## Results

In a complete synthetic 64-launch calendar, the earliest eight realized day 14 errors allowed 43 later bands. Only five launches had fully disjoint forecast horizons.

In the real archive no earlier errors were available and no future measurements could verify the projected ranges. The minimum of twenty disjoint starts was also unattainable in each window.

## Physics

An uncertainty range needs both prior matched errors and subsequent measured outcomes.

## Prediction

The coverage and interval scores remained unavailable in both years.

## Decision

Do not publish a calibrated range based on these dates.

## Limitations

Thermalito Diversion Pool on the Feather River. At WQ4 compare 336 hourly reconstructions with later CDEC WQ4 readings using only WQ4 and upstream WQ5 history available by timestamp. Two unseen transfer periods, August 2 to October 22 in 2021 and 2023. Start daily at 08 UTC for 64 days from August 5. Require the earlier 48 hourly pairs at both sites. Methods were developed on later years, so this reverse-time test cannot establish contemporaneous issuance. No competitor without an issue-matched site and quantity. Never use 2025.

Both calendar windows were empty at the two requested CDEC stations. The pre-existing 2024 and 2026 records cannot substitute for an independent test. No matched external product was established.

## Reproduction

Run python -B verify_final.py public, then follow reproduce.md to verify the original source archive, computation and empty-support checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-transfer-bounds-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-transfer-bounds-20261229.json)
