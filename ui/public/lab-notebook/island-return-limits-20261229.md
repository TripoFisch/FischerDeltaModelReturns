# Can the island share a limited load instead of mixing all its drainage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/island-return-limits-20261229.html) · Delta water sources · 2026-12-29 · completed

Area and receiving-capacity limits separately redistribute the same island load while leaving pumping rates alone.

## Question

Does balancing by contributing area or limiting the transfer to the sibling's capacity produce a distinct result?

## Method

Redistribute only within an island pair, preserving total load at every step and keeping the original discharges.

## Measured

Differences from complete sharing, observed and comparator scores and adverse changes.

## Results

Area allocation changed mean error from 433.93 to 433.93 µS/cm on 233 scored periods. 101 improved and 0 deteriorated by more than 5%. Across seven overlapping lead windows, 0 exceeded that loss limit. The eight withheld sites averaged 818.65 against 818.71 previously.

Capacity allocation changed mean error from 433.93 to 433.93 µS/cm on 233 scored periods. 101 improved and 0 deteriorated by more than 5%. Across seven overlapping lead windows, 0 exceeded that loss limit. The eight withheld sites averaged 818.68 against 818.71 previously.

Middle River moved from 53.24 to 52.79, 53.06 µS/cm. Bacon Island moved from 94.25 to 94.24, 94.25 µS/cm. Grant Line East moved from 134.42 to 134.42, 134.42 µS/cm. Grant Line Canal moved from 132.06 to 132.12, 132.08 µS/cm. These numbers follow the order above. At Middle River and Bacon Island, holding averaged 24.98 and 48.21 respectively.

Before these changes Sturgeon beat the last reading at 96 of 231 periods and DSM2 QUAL at 14 of 21. Paired error was 853.08 against QUAL at 859.41 µS/cm. Area allocation gave 96 wins over holding and 14 against QUAL, with paired mean error 852.92 µS/cm. Capacity allocation gave 96 wins over holding and 14 against QUAL, with paired mean error 853.03 µS/cm.

The largest relative imbalance in rate times concentration was 3.50e-16.

On the unrounded numbers the mean error rose by 0.00379 µS/cm with the area limit and by 0.00263 with the capacity limit. Both changes are too small to resolve as a practical difference with these data.

## Physics

Mapped drainage shares give a land-based limit. Restricting transfer to the historical range tests a separate constraint on the receiving water. Neither establishes measured pump operation.

## Prediction

The comparison uses a single eligible island and conditional water. An independent modern outlet record is still required.

## Decision

Retain the existing concentrations and keep the bounded alternatives as diagnostic comparisons.

## Limitations

A mapped drainage factor is neither a measured salt load nor a measurement of water quality at a second outlet.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked both allocations against all six controls and retained the original masks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/island-return-limits-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/island-return-limits-20261229.json)
