# Do past current swings predict the size of the next tides?

Registered December 28, 2026 UTC before evaluating this test.

Can a station response that preserves the forecast mean reduce current error without moving the clock?

New York timing adjustment increased October error at both meters. On the same matched two October and two December samples, estimate a dimensionless response from the ratio of standard deviations of measured and modeled speeds during the two days before issue. This tests how strongly a point responds to the modeled current including other tidal frequencies. Apply it to departures from the modeled target mean, preserving net signed current over exactly the next five days. Require 75% history coverage and a nonzero variance. Compare raw and held readings, one-to-one same-direction reversals and RMSE. This is a point measurement estimate. It does not reset solver flow.

Require lower current RMSE in at least three of the four cases, no loss over 5%, better mean absolute error overall, no drop in total sign agreement and no increase in typical reversal timing error. If passed, try these equations on the four Bay discharge series independently. Never transfer a gain value. No second choice after scoring.

Use current-transfer.json and four series from new-york-transfer-20261228. All development, no held reserve, no operational decision.
