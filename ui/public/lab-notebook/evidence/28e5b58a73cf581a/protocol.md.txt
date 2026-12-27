# High flow at the Atchafalaya fork

The control is `df09266a1ccb3446376b99c8c26592de22f81e5c`.
Use the [previous method](../twentysecond/README.md) for pairing. Keep the
upstream and tide readings as boundaries. Neither of the two outlet gauges
may provide boundary flow, stage, a rating, or a target fraction during a
run. Keep the pre-2024 sections and the 2011 diversion record unchanged.

## Selection and checks

Explore the four 2024 periods already scored and the previous seasonal and
December comparisons. Examine water level at both gauges as well as flow.
Separate the approach to the cut, the cut itself and the downstream fan.
Keep the network conservative at the fork. Reject a fit that depends on the
month, discharge or the state of the floodway. Record one candidate before
scoring any new periods. Do not use the new results to tune it.

- New periods start on February, March, May, June, August, September,
  November and December 5, 2024. Also start 22 days before April, May, June
  and July 13 in both 2025 and 2026. Each period allows eight days to settle
  and scores 14 UTC days. These dates do not repeat earlier seasonal score
  days. Adjacent flows may still be correlated. Report each year separately.
- Require 75% paired quarter hours per period and 72 pairs per day. High
  flow means the observed daily mean combined discharge is at least
  8,000 m³/s. This threshold is for reporting only. Require at least four
  usable periods in each group (2024 and 2025–26) and at least 28 high
  days across at least three periods in the combined sample.
- Require lower high-flow daily share RMSE, lower Wax Lake and Morgan City
  discharge RMSE and a smaller absolute mean Wax deficit on the high days.
  Combined flow RMSE may increase by at most 5% and neither gauge's level
  RMSE may increase by over 0.05 m. Apply the same share and flow bounds
  to the full new sample, with lower share error in each group separately.
- Require lower share error in the lower flows, in each previous seasonal
  set and in both December checks. On each of those comparisons keep both
  outlet and total flow RMSE within 5% and level errors within 0.05 m.
  Check instantaneous residual below 0.0001 m³/s and the exact 2011 replay.
  Explain tradeoffs. Keep a failed trial out of production.
