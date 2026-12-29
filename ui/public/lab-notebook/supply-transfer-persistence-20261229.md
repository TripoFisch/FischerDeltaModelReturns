# Can we separate a shared salt discrepancy from the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-persistence-20261229.html) · Delta salt supply · 2026-12-29 · completed

Demanding a discrepancy larger than the tidal fluctuations removed most adjustments. One large error still reached Turner Cut, and none of the six outside withheld gauges received a correction.

## Question

Does the persistent component observed at two donors transfer without the larger failures?

## Method

Require the discrepancy to exceed one centered fluctuation in the same direction over each earlier lead partition at both donors. Freeze the remaining common magnitude before each challenge.

## Measured

The same regional, held and paired conductivity errors and vetoes as for the path test, followed by December.

## Results

Only 14 of 233 station periods changed. Twelve improved. Regional mean error moved from 433.93 to 432.91 µS/cm, and the median from 134.35 to 131.88. Holding wins stayed at 96 of 231.

The six withheld gauges outside the original neighborhood remained unchanged across all 36 periods. No adjustment reached the 21 aligned QUAL comparisons. Sturgeon stayed at 14 wins with mean error 853.08 µS/cm against 859.41 for QUAL.

One whole-period error and 12 overlapping station-lead errors rose more than 5%. At Turner Cut, the October 3 estimate added 145.06 µS/cm. Error over the first two days climbed from 19.18 to 129.17 µS/cm.

Across the last day alone 9 of 12 adjusted periods improved, two worsened by more than 5%, and the regional mean fell from 434.73 to 432.91 µS/cm. In December there was no supported adjustment.

## Physics

A stable difference between a pair of meters can be specific to their own branches even when it survives every lead partition. The test does not demonstrate a shared supply at the next gauge.

## Prediction

The regional mean improved slightly. There was no actual transfer to the six outside withheld sites or the matched December panel.

## Decision

Reject this correction. Keep the unmodified reports and the full Turner Cut failure.

## Limitations

Centered fluctuations reflect unresolved measurement and model variability. They are not independent measurement uncertainty.

## Reproduction

Run python -B supply.py freeze persistence and python -B supply.py persistence. Use december.py for the separate challenge.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the centered-fluctuation challenge. Unchanged predictions remain visible in the totals.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-persistence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-persistence-20261229.json)
