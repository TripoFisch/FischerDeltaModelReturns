# Would late readings or uncertain gauges undo the shared salt result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-reporting-20261229.html) · Discovery Bay · 2026-12-29 · completed

Earlier estimated salt supply still helped with a two-day delay, but the gain shrank. All twelve ordinary improvements survived separate scale and single-reading checks. Eleven could be certified under the combined stress.

## Question

What survives if a complete earlier period arrives several days late, a reading is wrong or the observed scale shifts?

## Method

Repeat all conditional offsets under four reporting lags and two missing-data policies. Bound the sign of the adjustment under independent donor and target errors.

## Measured

Holding, competitor and regional comparisons on unshifted data. Worst-case change in squared error under scale and single-reading uncertainty.

## Results

The 24-hour control reproduced all original two-window scores and QUAL pairings exactly. With the latest eligible pair at either 48 or 72 hours, all eight affected cases improved. The nearby average was 65.18 µS/cm against 75.77 unchanged. Held local sites moved from 73.75 to 59.72. The number beating holding was 97 of 231 rather than the earlier 101.

With a seven-day delay the latest eligible pair still helped eight periods but gave only 96 holding wins, equal to the starting count. Skipping unavailable pairs instead left three affected periods at 48 hours and none at seven days.

Across the unchanged hydraulic arm, all 12 affected complete periods retained a positive squared gain under independent ±3% donor and target scale stresses. The single-reading bound also preserved all 12. Combining a deletion with the scale stress left 11 certifiable. OH4 on November 2 lacked the held-reading moment needed for the final bound.

At shorter leads even the supported intervals could be inconclusive. On November 2 the combined 3% and single-reading stress could not establish the sign for Middle River on days one and two or West Canal on days three through five. A negative bound does not establish an actual loss.

No tested delay introduced a nominal lead loss over 5% for the original hydraulic arm. It kept 14 of 21 aligned QUAL wins. With the latest available pair at 48 hours the aligned mean was 852.00 µS/cm against 859.41 for QUAL.

## Physics

The timing sensitivity fits a sustained discrepancy whose state changes between starts. The interval test allows field uncertainty without declaring any measurement defective.

## Prediction

A two-day lag keeps a smaller conditional gain. A longer lag can remove the advantage over the held reading, while actual publication times and missing supports still prevent forecast claims.

## Decision

Do not apply a live report offset. Seek archived vintages and independently timed physical evidence at Victoria Island, West Canal and the two held gauges.

## Limitations

These are assumed reporting delays and measurement stresses. Publication and physical records still need independent verification.

## Reproduction

Run python inlet_memory.py and then python inlet_reporting.py. The lag results use their own prior-only estimates. The sensor interval bounds use the previously chosen 24-hour rule and are separate from the nominal score tables.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Reproduced the earlier control at 24 hours. Retained unsupported and indeterminate measurements.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-reporting-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-reporting-20261229.json)
