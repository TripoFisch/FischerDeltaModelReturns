# How long does earlier river or drain water remain in the south Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/drain-history-older-20261229.html) · Delta water sources · 2026-12-29 · completed

The numerical handoff failed. Every nonzero linked test for the October 18 and November 2 starts lost more tracer than allowed by the budget rule.

## Question

Can an earlier week of inflow still matter at the end of a two-week prediction?

## Method

Pass independent conservative source labels between two archived water histories at their identical clock. Check the influence of mismatched cell volumes with another handoff.

## Measured

Model arrival at 43 station locations, water-volume discontinuities and tracer budgets.

## Results

Independent labels tracked water that entered 14 to 7 days before issue from named island drains or from the two main rivers. Both earlier intervals met their budget. On the later water, the November river and drain discrepancies were 4.10 and 3.89 parts per million. For October they were 14.70 and 6.63. The allowable discrepancy was 1 part per million.

Passing concentration across the whole common wet footprint instead of only the shared water volume produced the same four failures. The November empty restart had exactly zero tracer afterward. The common-volume handoffs themselves discarded under 0.015% of each incoming label, inside the 5% limit.

The August 19 simulation feeding September 3 had one tiny negative river value, about −1.24 × 10⁻³²². Its timestamp matched. The other two August label tests were nonnegative. This looks consistent with floating-point underflow. The strict nonnegativity rule was kept, with no clipping or September transfer.

No earlier-water percentages from these failures count as validated results. In particular, no evidence here supports changing a conductivity restart.

## Physics

The small differences in stored volume at the join did not explain the later conservation failure. A follow-up isolates the initial flow calculation of the later water history.

## Prediction

These are passive numerical tests. Their failures cannot be blamed on a field instrument and cannot be scored against a salinity reading.

## Decision

Reject the original handoff as a method of tracing water from earlier dates. Keep the earlier successful within-run labels separate.

## Limitations

Comparisons across the seam between water histories are conditional. There are no direct measurements of labeled water in the Delta.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The first failed assertion stopped the historical handoff. Repeated the exact test with failed records retained and evaluated the alternate transfer and empty control. No tolerance changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/drain-history-older-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/drain-history-older-20261229.json)
