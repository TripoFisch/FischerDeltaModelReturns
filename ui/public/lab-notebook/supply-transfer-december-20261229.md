# Does a November salt discrepancy last into December?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-december-20261229.html) · Delta salt supply · 2026-12-29 · completed

A frozen November correction improved average December conductivity error in four sets of forecasts. Only Bacon Island and Hood changed, and a short-lead failure at Hood cost a comparison with DSM2.

## Question

How well does a correction from the two November windows transfer to separate December starts and measurements?

## Method

Carry the frozen November estimates to matched conductivity records on the December ledger. Check nominal and publication clocks with row weights and equal votes per reading. Use only the already published development comparisons.

## Measured

Conductivity error, matched wins over DSM2 and holding, unavailable comparisons and all lead regressions above 5%.

## Results

Both archived ledgers passed the published pairing audit. They contain 78,448 matched rows across 34 starts. The four longer groups each supplied 29 conductivity records. Twenty-two matched both the August station code and model channel. Of the other seven, Prisoners Point used channel 42 in December and channel 41 in the earlier analysis. Two practical salinity records stayed separate. The short group had no qualifying meter under the two-issue rule.

Three station estimates survived the two November windows. The Prisoners Point correction was ineligible for transfer. The other two subtracted 66.49 µS/cm at Bacon Island and added 2.89 at Hood. No adjusted prediction went below zero.

Across nominal hours 6–119, average station error in µS/cm moved from 830.45 to 828.51 on the first ten starts, from 785.77 to 783.73 on the later ten, from 823.12 to 821.38 on five intervening starts and from 849.01 to 847.51 on five evening starts. The last two groups had unchanged medians.

The intervening group fell from 27 to 26 wins against DSM2 across 29 conductivity records while wins against holding increased from nine to ten of 22. The other three groups kept their whole-band win counts. At Hood, the first publication-based band in the intervening group worsened from 10.29 to 12.12 µS/cm, an increase of 17.8%. All 16 overlapping checks with harm above 5% were at Hood.

On those intervening starts the whole-band Hood error rose from 10.67 to 11.07 µS/cm against 10.86 for DSM2. At Bacon Island it fell from 65.00 to 14.23 µS/cm against 76.03 for DSM2 and 20.87 for holding. The sites moved in opposite directions.

The stricter persistence and through-route rules made no correction to any supported December record. The separate motion study tests three more ways of restricting the transfer.

## Physics

The two changing stations are in different parts of the Delta. The earlier measurements do not show that they experienced the same salt source, and the later model had a different starting adjustment.

## Prediction

The equal-station mean gain depended on two places. The Hood regression and loss against DSM2 prevent acceptance. These repeated December comparisons cover less than five days.

## Decision

Retain the December control. Use the recorded timestamps to separate direction mistakes from overshooting the answer. No forecast was replaced.

## Limitations

The target intervals overlap one another. These previously studied December checks use a different control. They do not provide a live test or reach two weeks.

## Reproduction

Run python -B december.py after supply.py has generated the frozen adjustment file for a method. The program checks both archived ledgers through the original audit.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked the two original source ledgers and retained both clocks and weighting methods. No protected comparisons were used.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-december-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-december-20261229.json)
