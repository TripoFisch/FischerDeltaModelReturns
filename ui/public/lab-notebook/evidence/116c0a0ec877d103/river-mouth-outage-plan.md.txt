# Does fitting the tide directly on paired observations recover from regular telemetry gaps?

Registered December 29, 2026 UTC before evaluation.

Mean removal by a full 25-hour moving window fails if any short burst of readings is missed each day. Using a paired intercept and slow drift can avoid filling gaps.

Remove a constant and linear trend from the paired solver and gauge histories by projection, then fit a two-component derivative response at valid points. Separately compare omitting a linear trend and using a 25 h rolling mean with at least two thirds coverage. Require half the prior readings and at least 12 samples per quarter of the fitted interval. Test the original recurring three-hour gaps and complete histories. No interpolated observations. Reject ill-conditioned fits or a negative in-phase gain.

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.
