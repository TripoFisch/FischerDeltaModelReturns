# Do repeated agency columns mean we have to omit a river?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-duplicate-columns-20261231.html) · Forecast verification · 2026-12-31 · completed

The older files repeated four San Joaquin flow columns with identical values. Restoring them brought all fourteen sites into the monthly comparison and exposed a problem on the full fourteen days.

## Question

Can we restore the San Joaquin comparison without guessing between repeated forecast columns?

## Method

Use only the original 168 river-seasons receipts. Keep each file's checksum, issue clock and observation cutoff. The previous single-column sample is frozen. Inspect repeated QINE headings by point and type only. Require identical raw data tokens for every dated row in all copies, including blank locations. Reject the point if a single value differs, if a row is short, or if the clocks are not unique. Unrelated points are still eligible. Test conflicting, blank, equivalent-looking and exact columns before scoring.

Run the unchanged river-seasons forecast and score scripts with only the alternate column reader. All 140 existing predictions must match the frozen rows exactly, including clocks and the precise numerical predictions. Keep all original sample limitations, report additions separately and retain the previous decision criteria. The replay cannot promote a forecast or change the observation record.

## Measured

Archive column count, time stamps, agreement and recovered cases.

Station discharge error in cubic metres per second and performance on both overlapping and full-length windows.

## Results

All 34,656 pairs of raw fields matched across 96 repeated point and issue combinations. The original 140 station forecasts reproduced exactly. The archive supplied 48 more starts, of which 45 had enough subsequent observations. Monthly coverage increased from 99 to 144 usable starts. No new late-November starts qualified.

All seasons now covered at least eleven gauges. Over 32,747 shared measurements, the daily projection gave a median station error of 16.619 m³/s against 16.738 for CNRFC. It was closer at thirteen of fourteen locations but eight advantages were under 1%. Its pooled absolute error was 10.325 against 11.043.

Across 48,275 observations in the full fourteen days, the median station error was 24.823 m³/s against 22.936 for holding. The projection beat holding at ten of fourteen sites and reduced average absolute error from 34.019 to 17.541. The median was particularly sensitive to the two Cache Creek gauges. Neither the shared window nor the full-period median beat holding.

Including these stations changed the interpretation of the earlier ten-station result. The long-range forecasts require improvement even where the typical agency comparison appears favorable. The three recent starts with real gauge receipts still showed substantial losses to holding.

## Physics

Identical columns are one source. Counting them once restores a measurement without increasing its weight. Unequal or incomplete repeated values remain ambiguous.

## Prediction

The extended sample passed the coverage requirement but every alternative failed the full-period check against holding. These are monthly input replays and do not rank operational forecasts.

## Decision

Accept matching copies as a single series for this diagnostic. Keep the operational flow forecast unchanged. Investigate the two Cache Creek gauges and the last four to five days after agency guidance ends.

## Limitations

Earlier results are known for the previously included stations. This is a coverage audit, not a new blind experiment. The original agency input is shared by the comparison models.

## Reproduction

Run the controlled column test as documented in README.md and compare the receipt with the earlier seasonal archive. Read columns.json for every repeated field.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Accept matching copies as a single series for this diagnostic. Keep the operational flow forecast unchanged. Investigate the two Cache Creek gauges and the last four to five days after agency guidance ends.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-duplicate-columns-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-duplicate-columns-20261231.json)
