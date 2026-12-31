# Sensitivity of Delta comparisons to sampling and common measurement error

The scores here reproduce the twice-daily comparison at 00 UTC on 31 December. This is a diagnostic. Only the constant bias calculation changes every reading by the same amount. No reading is repaired or discarded in the published scores.

## Reproduce

Use the frozen ledger and measurement store specified in [the matching experiment](../delta_halfday_20261231/README.md). Set PYTHONPATH to include this study, the repository's python directory and the installed scientific dependencies. Use a fresh destination.

```
python -m pytest -q test_margin.py
python compare.py STORE NEW_FOLDER
```

The script verifies the published checksum, matches the original issue dates and catches a change to any of the 420 station-day error pairs. All 67,679 observations of forecast error must reproduce on the same dated archive. Later additions to the store can change the eligible sample.

## Interpret the two tables

In readings.csv each row represents one gauge, quantity and lead window. Day 14 is also included in days 8 through 14. Do not sum those windows. The difference column gives Sturgeon minus DSM2 mean squared error in squared units. Negative values favour Sturgeon. The equal column gives each unique observation time the same weight. Columns starting with reading, day and release give the count, reversals, ties and range after omitting one observation time, one UTC observation date or one UTC publication date respectively. All paired forecasts involving the omitted group leave together. Stable means the winner survives every deletion and equal weighting. This cannot establish the statistical significance or practical importance of a difference.

For errors a and b against the same reading, their squared difference in error is a² − b². Adding a common offset x to that reading changes the difference by −2x(a − b). The offset column solves for the same signed x at every time that would tie the two scores. The adverse column allows either sign independently at each measurement time. Sum the contrast a − b over forecasts of that time before taking its absolute value. Divide the absolute sum of the original squared error differences by twice the sum of these grouped absolute contrasts. This is the smallest worst-case bound per measurement that could tie the two scores. A blank means the offset cannot create a tie. Neither estimate is a measured instrument uncertainty.

The level columns divide the squared error of each forecast's daily mean, weighted by that day's pair count, by the total squared error. Variation is the remaining error after removing each daily mean. These are measured at the sampled hours. Even a perfect branching model can have a large daily mean error if it receives the wrong salt. Sparse sampling can also mix tidal variation into the daily mean. Never infer a particular source or residence time from the fraction alone.

The sensitivity.csv summaries report medians by gauge in each unit. The daily share uses only sites without any single-reading days in that window. There were no such sites on day 14. The multi share retains each site's days with at least two paired readings and omits individual one-reading days from this decomposition only. It still includes days with poor coverage of the tidal cycle. Every reading stays in the official error and influence screens. The median offset is an absolute magnitude. Ranges and individual values are in readings.csv.
