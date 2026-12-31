# Testing ranges for salt forecasts

This analysis asks how much a fixed forecast could miss by. All three ranges surround the same historical [river signal trial](../delta_river_turnover_20261231/README.md). Only forecasts admitting both the candidate and a past reading enter the comparison. A forecast with no range counts as missing. No width was estimated using a future error or a competing model.

The static estimate uses variation around the historical median. The change estimate uses the differences between past samples separated by the same number of hours as the forecast lead from the last reading. Residual removes fitted tidal variation first. A 90% cutoff is applied to absolute differences. Multiple readings in one hour become one median. Gaps stay gaps. The issue and publication clocks are retained. A site can move between database point identifiers. Match by its explicit forecast point on that issue and check the issued value, age and history counts.

## Reading the files

Station rows show the proportion below and above each interval as well as coverage. A pair gives equal weight to each scored forecast. A reading gives equal total weight to each distinct observed time at that station, divided among the forecasts compared with it. Summary rows give equal weight to stations with data. Width and [interval score](https://search.r-project.org/CRAN/refmans/scoringutils/html/interval_score.html) use the original units. The score charges twenty units for each unit missed outside a 90% interval, in addition to its full width. Smaller scores are better. The static method is the control and cannot pass its own improvement test. Scores for salinity and conductance cannot be combined.

Read full and d01 through d14 on the original overlapping issues. Late and latest are separate groups with three and one elapsed days. Repeated days, issue selection, changes in the releases and a single season prevent generalization. Widths estimated from an active tide or a quiet period can be misleading during the next event. A hit rate here is historical coverage, never a promised probability.

## Reproduction

Use the earlier [salt forecast archive](../delta_tide_age_20261231/README.md) and the exact [turnover trial](../delta_river_turnover_20261231/README.md) files. Add their import paths and this directory to PYTHONPATH. The private ledger and verification snapshot end at December 31 00 UTC. No later forecasts or observations should be present.

```sh
python -m pytest -q test_bands.py test_band_score.py
python band_lock.py STORE/ledger/sf-bay-delta.sqlite TURNOVER/forecast.jsonl NEW_FOLDER
python band_score.py STORE TURNOVER NEW_FOLDER
```

The first stage stores only private widths at each available target and a digest. Check the digest in bands.json before scoring. The scorer also reproduces all 56,418 original two-model pairs over fourteen days before restricting to supported cases. Point errors are unchanged.
