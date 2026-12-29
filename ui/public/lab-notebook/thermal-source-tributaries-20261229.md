# Where did the late-November 2024 Bend Bridge water enter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-tributaries-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Four measured tributaries supplied roughly three quarters of the water added between Keswick and Bend Bridge.

## Question

The seven verification days ending November 22 through 28 account for 98.4% of the squared Bend Bridge flow error in the summer calendar. A high reading alone cannot identify lateral flow or a gauge fault.

## Method

Retrieve USGS archived discharge for November 14 through December 1, 2024 at the already configured Keswick, Bend Bridge, Clear Creek, Cow Creek, Cottonwood Creek and Battle Creek sites. Check the CDEC upstream and downstream values against colocated USGS stations. Sum the four tributary daily means with Keswick without lag and with a fixed one-day lag for sensitivity. Compare with Bend Bridge totals and peak timing, requiring 18 or more distinct measured hours per day per station. Preserve exact UTC timestamps, units, flags and hashes. No forecasting use of future releases or tributary readings.

## Measured

These observations describe the held result after the fact. Only common days count. Report support by station, persistent differences and remaining water imbalance. No selection of a lag, flow removal, extra model change, claim of independent instrumentation or claim about a weather event without data.

## Results

The seven days ending November 22–28, 2024 carried 381.34 million m³ past Bend Bridge and 70.97 million past Keswick. Cow Creek supplied 115.00 million and Cottonwood Creek 75.99 million. With Battle and Clear the four reached 233.30 million.

The remaining difference was 77.07 million m³, or 81.56 million with incoming gauges moved a day earlier. The four tributaries peaked on the November 23 water day. The two reports at Bend Bridge differed by a mean absolute 0.96 m³/s over 409 hours.

## Physics

The geographic timing and magnitudes support a large lateral pulse. These gauges do not close the full budget and endpoint reports can share instruments.

## Prediction

No later inflow was supplied to any forecast. This calculation cannot establish the predictability of a surge.

## Decision

Prioritize dated rainfall guidance and independent runoff at Cow and Cottonwood creeks without deleting any scored day.

## Limitations

Post-challenge diagnosis using the original 2024 and 2026 comparisons. The primary results and model choices are already known. No new predictor, model selection, exclusions or changes to the original transfer test. The retrospective records lack gauge receipt times. Weather was archived at issue, hydrology is assessed at measurement time. No matching external issued 14-day water or discharge forecast.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-tributaries-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-tributaries-20261229.json)
