# Can a literal shift of the tide improve on a slope approximation?

Registered December 29, 2026 UTC before evaluation.

Adding a coefficient times the slope changes higher harmonics more than the main tide. A lag in arrival time should instead shift the full waveform.

Keep the existing prior 72 hours and its 25-hour subtraction. Estimate the phase and gain from the two original coefficients. Test a literal signed shift on the five-minute prediction with interpolation, endpoint clamping and a zero-integral adjustment. Separately test the lag at unit gain, the gain without a lag, a reversed lag, and the original first-order correction. Compare directly with the stronger 72-hour baseline and unadjusted water. Report travel-time estimates by location.

Recover the stored 72-hour reference and unadjusted series on their native clocks before scoring. No future gauge observations in an estimate. Report root mean square error separately for the whole trace, both weeks, last day, signs, misses, false turns, mean lag, and nominal and held pre-start cases. Require at least 80% observations per window, no >5% local losses against the solver, no more total false or missed reversals on primary starts and improvements in typical and mean error on both main and extra cases. Report any trade relative to the much stronger three-day response separately. Repeat the ±15 minute, ±3% and delay screens. Keep net volume across each complete trace to 1e-10 relative or tighter. No changes to physical cells or claims about transporting water.

Four USGS discharge estimates at 106, 144, 310 and 430 from the six development dates and non-overlapping prelaunch checks described by current.py and stress_flow.py. These are local estimates from the historical hydraulic solution. Historical calibration information was available to the hindcast. No equivalence to an issued river forecast, external model comparison, or production activation. The same cases were examined earlier.
