# Using the later part of a forecast to test a rising front

All future values used to identify reversals are model predictions archived with the forecast. No later measurement enters this calculation. This study was designed after inspecting the historical forecast errors. The public scorecard must continue to report the original forecasts.

## Reproduction

Use the [drift experiment](../delta_drift_20261231/README.md) and include its directory and this directory in PYTHONPATH. Keep the same ledger and scoring snapshot through 00 UTC on December 31. Use the forecast.jsonl produced in that earlier study. Choose a new folder.

```
python -m pytest -q test_early_context.py
python lock_context.py PREVIOUS/forecast.jsonl STORE/ledger/sf-bay-delta.sqlite NEW
python score_context.py STORE NEW
```

The first script verifies the prior forecast hash and reproduces the admissible observations and existing local estimates for each supported gauge. It reads no outcome store. The second verifies each previously issued score and reports the new estimates.

## What to compare

* **lasting** keeps the earlier joint forecast's change to the local drift limit only to the extent that the predicted change persists through the end of the issued series. The order and definition of the end of each series are fixed before looking at verification outcomes.
* **magnitude**, **signed** and **phase** additionally limit the first part of that trajectory using past forecast errors already known at the nominal start. The history uses the same archived point and times exactly on quarter hours from the previous 72 hours. Earlier forecast origins are searched back five days to allow for publication and lead. Observations without such a prior forecast supply no evidence of a miss. After 50 nominal hours these three variants match lasting exactly.
* The **all** view uses the published trajectory where data are missing. The **eligible** view supplies the holding control. Full, day 14, three-day and one-day panels have different issue dates. The exact-time sensitivity uses a smaller set of stations. The station metric is root mean square error (RMSE). Network error is the median of these station errors. Pooled mean absolute error (MAE) weights paired measurements equally.
* coverage.json records each supported start and the editions of earlier forecasts used in that calculation. olderReleases counts records from a different software release. Active flags identify starts with enough historical matches. Reused observations across issue windows are not independent.
