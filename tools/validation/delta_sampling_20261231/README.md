# What sparse measurements do to the Delta error budget

Use the archived inputs from [the gauge sensitivity study](../delta_margin_20261231/README.md). Include this directory and the delta_margin_20261231 directory in PYTHONPATH, plus the repository python directory and its dependencies. Use a fresh output directory.

```
python -m pytest -q test_sampling.py
python sampling.py STORE NEW_FOLDER
```

## Reading the output

* counts.csv records one classification per gauge and measurement. Each start is counted once in priority order. A day one that is not a regular 24-point hourly series fails first, then a day 14 with fewer than two readings, then any duplicate or unmatched clock.
* rotation.csv keeps full and late scores on the same accepted starts. Numeric rows 0 through 23 apply the sparse day 14 mask to day one. Zero preserves the clock exactly. Higher values rotate both predictions and the observation together. The sparse mask never changes the pairing. Level is the sum of the squared daily mean signed errors weighted by daily count, divided by the sum of squared errors. The model with lower root mean square error wins the row.
* classification.csv uses the Sturgeon level fraction. The hourly, direct, minimum, maximum and late columns are the hourly control, the unrotated mask, the extremes of 24 rotations, and the matched day 14 result. Above marks a later fraction higher than any rotated sample. Mixed includes a change between actual days as well as reversals caused by thinning. Winner changes compare the identity of the closer model in each thinned first day with the full first day.

These shares describe the error at scheduled samples. They cannot measure salt supply or identify a deficient physical process by themselves. A small difference can switch the closer forecast without making either forecast useful. No mask results enter the issued scorecard.
